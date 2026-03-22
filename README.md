# 🤖 RAG Chatbot — Document Q&A System

Ask questions about your PDF, DOCX, and TXT files using AI.
Powered by **Groq LLaMA 3** + **ChromaDB** + **HuggingFace Embeddings** + **FastAPI**.

---

## 📁 Project Structure

```
simple_rag/
├── app/
│   ├── __init__.py
│   └── main.py          ← FastAPI backend (all API logic)
├── templates/
│   └── index.html       ← Frontend (served by FastAPI at /)
├── static/              ← Empty for now (CSS/JS files go here later)
├── chroma_db/           ← Auto-created when you upload documents
└── .env                 ← Your API keys (you create this)
```

---

## ⚙️ Requirements

- Python **3.11** (not 3.14 — most AI packages don't support it yet)
- A free **Groq API key** → https://console.groq.com

---

## 🚀 Setup — Step by Step

### Step 1 — Download and extract the project

Extract `simple_rag.zip` to your Desktop or any folder.

```
C:\Users\hp\Desktop\simple_rag\
```

---

### Step 2 — Open terminal in the project folder

In VS Code:
- Open the `simple_rag` folder
- Press `` Ctrl+` `` to open the terminal

---

### Step 3 — Create a virtual environment with Python 3.11

```bash
py -3.11 -m venv venv
```

Activate it:

```bash
# Windows
venv\Scripts\activate

# Mac / Linux
source venv/bin/activate
```

You should see `(venv)` at the start of your terminal line.

---

### Step 4 — Install all packages

Run these one by one:

```bash
pip install --upgrade pip

pip install fastapi uvicorn[standard] python-multipart jinja2

pip install langchain langchain-community langchain-groq langchain-huggingface langchain-chroma langchain-text-splitters

pip install chromadb>=0.5.0

pip install sentence-transformers

pip install pypdf docx2txt

pip install python-dotenv
```

> **Note:** `sentence-transformers` downloads the embedding model (~80 MB) on first run. This is normal.

---

### Step 5 — Create your `.env` file

Create a file named `.env` inside the `simple_rag/` folder (same level as the `app/` folder).

```
simple_rag/
├── app/
├── templates/
├── .env          ← create this file here
```

Add this line inside `.env`:

```
GROQ_API_KEY=gsk_your_actual_key_here
```

Get your **free** Groq API key at: https://console.groq.com

> ⚠️ Never share this file or commit it to GitHub.

---

### Step 6 — Run the server

```bash
uvicorn app.main:app --reload --port 8000
```

You should see:

```
✅ Server running at: http://127.0.0.1:8000
INFO:     Application startup complete.
```

---

### Step 7 — Open in browser

Go to: **http://127.0.0.1:8000**

The chatbot UI will load automatically.

---

## 💬 How to Use

| Step | Action |
|------|--------|
| 1 | Click **"Click to choose file"** in the left panel |
| 2 | Select a PDF, DOCX, or TXT file |
| 3 | Click **"Upload & Index"** button |
| 4 | Wait for indexing to complete (green progress bar) |
| 5 | Type your question in the chat box |
| 6 | Press **Enter** to send |
| 7 | Get your answer with source citations |

---

## 🔗 API Endpoints

| Method | URL | What it does |
|--------|-----|--------------|
| GET | `/` | Opens the chat UI |
| GET | `/api/status` | Check if index is ready |
| POST | `/api/upload` | Upload and index documents |
| POST | `/api/ask` | Ask a question |
| DELETE | `/api/reset` | Clear all indexed documents |
| GET | `/docs` | Swagger API documentation |

---

## 🧠 How RAG Works (Simple Explanation)

```
You upload a PDF
       ↓
PDF is split into small chunks (1000 characters each)
       ↓
Each chunk is converted to numbers (embeddings) by HuggingFace
       ↓
Numbers are stored in ChromaDB (vector database on your disk)
       ↓
You ask a question
       ↓
Question is converted to numbers
       ↓
ChromaDB finds the 3 most similar chunks
       ↓
Chunks + Question are sent to Groq LLaMA 3 (the AI)
       ↓
LLaMA 3 reads the chunks and writes your answer
       ↓
Answer appears in the chat with source citations
```

---

## 📦 Tech Stack

| Component | Library | Purpose |
|-----------|---------|---------|
| Web Framework | FastAPI | Backend API + serve HTML |
| Template Engine | Jinja2 | Render index.html |
| LLM | Groq (LLaMA 3.1 8B) | Generate answers |
| Embeddings | HuggingFace all-MiniLM-L6-v2 | Convert text to vectors |
| Vector Store | ChromaDB | Store and search vectors |
| RAG Framework | LangChain | Connect all components |
| PDF Loader | PyPDF | Read PDF files |
| DOCX Loader | Docx2txt | Read Word files |
| Environment | python-dotenv | Load API keys from .env |

---

## ❓ Supported File Types

| Extension | Type |
|-----------|------|
| `.pdf` | PDF documents |
| `.docx` | Microsoft Word |
| `.txt` | Plain text |

---

## 🐛 Common Errors and Fixes

| Error | Cause | Fix |
|-------|-------|-----|
| `GROQ_API_KEY not set` | Missing .env file | Create `.env` with your key |
| `ModuleNotFoundError` | Package not installed | Run the pip install commands again |
| `No module named langchain.text_splitter` | Old import style | Use `langchain_text_splitters` |
| `chromadb` install fails | Wrong Python version | Must use Python 3.11 |
| `500 Internal Server Error` | Jinja2 template conflict | Never use `{%` or `}}` in HTML comments |
| Server shows `Offline` | uvicorn not running | Run `uvicorn app.main:app --reload` |
| Slow first upload | Model downloading | HuggingFace model downloads once (~80MB) |

---

## 🔄 Reset the Chatbot

Click the **Reset** button in the top-right corner of the UI.

Or call the API directly:

```bash
curl -X DELETE http://127.0.0.1:8000/api/reset
```

This deletes the `chroma_db/` folder and clears all indexed documents.

---

## 📝 Sample Test Questions

After uploading `pet_care_guide.pdf`:

```
What should I feed a dog?
How often should cats be fed?
What water temperature do goldfish need?
Which parrot species is the best talker?
What is GI stasis in rabbits?
What foods are toxic to dogs?
How long do parrots live?
```

---

## 🗂️ File Descriptions

### `app/main.py`
The entire backend in one file. Contains:
- FastAPI app setup
- File upload and chunking logic
- ChromaDB vector store management
- LangChain LCEL chain (retriever + prompt + LLM)
- All API endpoints

### `templates/index.html`
The entire frontend in one file. Contains:
- HTML structure
- CSS styling (WhatsApp-style chat bubbles)
- JavaScript for API calls, file upload, chat

### `.env`
Your secret API keys. Never share this file.

### `chroma_db/`
Auto-created folder where ChromaDB saves your document vectors.
Delete this folder to reset the index manually.

---

## 👨‍💻 Author

**Om Prakash Yadav**
Python Developer | Data Scientist | AI & GenAI Engineer
- GitHub: github.com/omprakash653
- LinkedIn: linkedin.com/in/om-prakash-yadav-517349219
- Portfolio: omprakash653.netlify.app
