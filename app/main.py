import os
import shutil
import tempfile
from pathlib import Path
from typing import Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, UploadFile, File, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from dotenv import load_dotenv

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_community.document_loaders import PyPDFLoader, TextLoader, Docx2txtLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()

# ── Paths ─────────────────────────────────────────────────────
BASE_DIR  = Path(__file__).resolve().parent.parent
TEMPLATES = BASE_DIR / "templates"
STATIC    = BASE_DIR / "static"
CHROMA    = BASE_DIR / "chroma_db"

TEMPLATES.mkdir(exist_ok=True)
STATIC.mkdir(exist_ok=True)

# ── State ─────────────────────────────────────────────────────
_embeddings = None
_vectorstore = None
_chain = None
_doc_count = 0

# ── App ───────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    print("\n✅ Server running at: http://127.0.0.1:8000\n")
    yield

app = FastAPI(lifespan=lifespan)
app.mount("/static", StaticFiles(directory=str(STATIC)), name="static")
templates = Jinja2Templates(directory=str(TEMPLATES))

# ── Helpers ───────────────────────────────────────────────────
def get_embeddings():
    global _embeddings
    if _embeddings is None:
        _embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    return _embeddings

def build_chain(vs):
    llm = ChatGroq(
        groq_api_key=os.getenv("GROQ_API_KEY"),
        model="llama-3.1-8b-instant",
        temperature=0
    )
    retriever = vs.as_retriever(search_kwargs={"k": 3})
    prompt = ChatPromptTemplate.from_messages([("human",
        "Answer using the context only. If not found say 'I dont know'.\n\nQuestion: {question}\n\nContext: {context}"
    )])
    return {"context": retriever, "question": RunnablePassthrough()} | prompt | llm

def load_docs(path, filename):
    ext = Path(filename).suffix.lower()
    if ext == ".pdf":   return PyPDFLoader(path).load()
    if ext == ".docx":  return Docx2txtLoader(path).load()
    if ext == ".txt":   return TextLoader(path, encoding="utf-8").load()
    raise ValueError("Unsupported file")

# ── Schemas ───────────────────────────────────────────────────
class AskRequest(BaseModel):
    question: str

# ── Routes ────────────────────────────────────────────────────
@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"request": request},
    )

@app.get("/api/status")
def status():
    return {"ready": _vectorstore is not None, "doc_count": _doc_count}

@app.post("/api/upload")
async def upload(files: list[UploadFile] = File(...)):
    global _vectorstore, _chain, _doc_count
    all_docs = []
    with tempfile.TemporaryDirectory() as tmp:
        for f in files:
            dest = Path(tmp) / f.filename
            dest.write_bytes(await f.read())
            all_docs.extend(load_docs(str(dest), f.filename))

    if not all_docs:
        raise HTTPException(422, "No content found in files")

    chunks = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200).split_documents(all_docs)
    emb = get_embeddings()

    if _vectorstore is None:
        _vectorstore = Chroma.from_documents(chunks, emb, persist_directory=str(CHROMA))
    else:
        _vectorstore.add_documents(chunks)

    _chain = build_chain(_vectorstore)
    _doc_count += len(chunks)

    return {"status": "ok", "chunks": len(chunks), "total": _doc_count}

@app.post("/api/ask")
async def ask(req: AskRequest):
    global _chain, _vectorstore
    if not _vectorstore:
        raise HTTPException(404, "Upload a document first")
    if not _chain:
        _chain = build_chain(_vectorstore)

    result = _chain.invoke(req.question)

    sources = []
    for doc in _vectorstore.as_retriever(search_kwargs={"k": 3}).invoke(req.question):
        sources.append({
            "file": Path(doc.metadata.get("source", "doc")).name,
            "page": doc.metadata.get("page", "-"),
            "text": doc.page_content[:150]
        })

    return {"answer": result.content, "sources": sources}

@app.delete("/api/reset")
def reset():
    global _vectorstore, _chain, _doc_count
    if CHROMA.exists():
        shutil.rmtree(CHROMA)
    _vectorstore = None
    _chain = None
    _doc_count = 0
    return {"status": "reset"}