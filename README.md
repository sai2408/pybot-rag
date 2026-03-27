# 🤖 PyBot RAG — Python Tutor with Document Intelligence

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![Google Gemini](https://img.shields.io/badge/Google-Gemini%20API-orange?logo=google&logoColor=white)
![ChromaDB](https://img.shields.io/badge/Vector_DB-ChromaDB-8B5CF6)
![SentenceTransformers](https://img.shields.io/badge/Embeddings-SentenceTransformers-green)
![RAG](https://img.shields.io/badge/Architecture-RAG-FF6B6B)
![Status](https://img.shields.io/badge/Status-Active-brightgreen)

A RAG-powered (Retrieval-Augmented Generation) Python tutor chatbot that answers questions from **your own PDF and text documents** — and falls back to Gemini's training knowledge when needed.

---

## 🧠 What is RAG?

**Retrieval-Augmented Generation** = Give your LLM a personal knowledge base.

Instead of relying only on what the model was trained on, RAG:
1. Loads your documents (PDFs, text files)
2. Breaks them into chunks and converts them to vectors
3. When you ask a question, finds the most relevant chunks
4. Sends those chunks as context to the LLM
5. The LLM answers using **your documents** as the source

```
Your Question
     │
     ▼
[Embedding Model] ──► Vector Search in ChromaDB
                              │
                    Most Relevant Chunks
                              │
                              ▼
               [Gemini LLM + Your Context] ──► Answer
```

---

## ✨ Features

- 📄 **PDF + TXT support** — drop files in `data/` and they're automatically indexed
- 🔍 **Semantic search** — finds relevant content even if you don't use exact keywords
- 📊 **Relevance scoring** — shows match % per source, ignores low-quality matches
- 🔁 **Smart fallback** — if docs don't have the answer, uses Gemini's training knowledge
- 🐛 **Debug mode** — inspect similarity scores for any query
- ♻️ **Reindex command** — reload docs without restarting (Windows-safe)
- ⏱️ **Rate limit handling** — auto-retry with wait on Gemini 429 errors
- 🧠 **Conversation memory** — keeps last 10 turns of context

---

## 🗂️ Project Structure

```
pybot-rag/
│
├── pybot.py          # Main chatbot loop (RAG-powered)
├── rag.py            # RAG engine: load, chunk, embed, retrieve
│
├── data/             # 📂 Drop your PDFs and .txt files here
│   └── your_notes.pdf
│
├── vector_store/     # Auto-created by ChromaDB (don't edit)
│
├── .env              # Your API key (never commit this!)
├── .gitignore
└── README.md
```

---

## ⚙️ Setup & Installation

### Prerequisites
- Python 3.10+
- A [Google Gemini API key](https://aistudio.google.com/app/apikey)

### Installation

```bash
# Clone the repo
git clone https://github.com/YOUR_USERNAME/pybot-rag.git
cd pybot-rag

# Install dependencies
pip install google-genai chromadb sentence-transformers pymupdf python-dotenv

# Create your .env file
echo "GEMINI_API_KEY=your_key_here" > .env

# Add your documents
# Drop any .pdf or .txt files into the data/ folder
```

### Run

```bash
python pybot.py
```

On first run, it will automatically index all documents in `data/`.

---

## 💬 Commands

| Command | Description |
|---|---|
| `quit` | Exit the chatbot |
| `memory` | View conversation history |
| `clear` | Reset conversation memory |
| `reindex` | Reload all documents from `data/` |
| `debug <question>` | Show similarity scores for a query |

---

## 🔧 How It Works

### 1. Document Loading (`rag.py`)
- Reads all `.txt` and `.pdf` files from the `data/` folder
- PDFs are parsed page by page using `PyMuPDF (fitz)`

### 2. Chunking
- Text is split into chunks of **400 characters** with **50-character overlap**
- Overlap ensures context isn't lost at chunk boundaries

### 3. Embedding & Storage
- Each chunk is embedded using `all-MiniLM-L6-v2` (fast, lightweight, local)
- Vectors are stored in **ChromaDB** with cosine similarity index
- Persisted to `vector_store/` — no re-embedding on restart

### 4. Retrieval
- Your question is embedded with the same model
- Top 3 most similar chunks are retrieved
- Only chunks with **≥ 62% relevance** are used as context
- Below threshold → falls back to Gemini training knowledge

### 5. Generation
- Context + question are sent to `gemini-2.5-flash-lite`
- Response shows source: `[source: docs]` or `[source: training]`

---

## 📊 Example Output

```
You: What is a list comprehension?

PyBot: A list comprehension is a concise way to create lists in Python...

  [Source: python_notes.pdf | Relevance: 87.3%]

  [tokens:342 | source:docs | turns:2]
```

```
You: debug list comprehension

  [DEBUG] Query: 'list comprehension'
  ──────────────────────────────────────────────────
  [1] 87.3% | python_notes.pdf | A list comprehension allows you...
  [2] 74.1% | python_notes.pdf | You can also add conditions to ...
  [3] 61.2% | python_basics.txt | Loops and iterations in Python...
  ──────────────────────────────────────────────────
```

---

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python 3.10+ | Core language |
| Google Gemini API (`gemini-2.5-flash-lite`) | LLM for generation |
| `sentence-transformers` (`all-MiniLM-L6-v2`) | Local embedding model |
| ChromaDB | Vector database (persistent, local) |
| PyMuPDF (`fitz`) | PDF text extraction |
| `python-dotenv` | Environment variable management |

---

## 🗺️ Roadmap

- [x] PDF + TXT document loading
- [x] Chunking with overlap
- [x] ChromaDB vector storage
- [x] Semantic retrieval with relevance threshold
- [x] Gemini fallback when docs don't have the answer
- [x] Debug mode for similarity scores
- [ ] Web UI with FastAPI + React
- [ ] Multi-collection support (switch between doc sets)
- [ ] Deployment on GCP Vertex AI
- [ ] Hybrid search (semantic + keyword BM25)

---

## 🔒 .gitignore

Make sure your `.gitignore` includes:

```
.env
vector_store/
data/
__pycache__/
*.pyc
```

> ⚠️ Never commit your `data/` folder if it contains personal or copyrighted PDFs.

---

## 🤝 Connect

- 💼 [LinkedIn](https://www.linkedin.com/in/sai-vardhan-thimmisetty/)
- 🐙 [GitHub](https://github.com/sai2408)

---

## 📄 License

MIT License — feel free to learn from, fork, or build on this.

---

> *"RAG is what happens when you give your AI a library card."* 📚🤖
