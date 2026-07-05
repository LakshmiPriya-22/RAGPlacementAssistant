# 🎓 AI Placement Assistant

An **Advanced RAG (Retrieval-Augmented Generation)** chatbot that helps engineering students with placement preparation — eligibility criteria, company packages, interview prep, and personalized resume analysis.

---

## 🏗️ Architecture

```
User Query (Text / Voice)
        ↓
   Streamlit UI
        ↓
  Query Transformer  ←──  Conversation Memory
        ↓
  Intelligent Router  →  db | compare | web | chitchat
        ↓
  ┌─────────────────────────────────┐
  │     Hybrid Retrieval Pipeline   │
  │  Dense (ChromaDB) + BM25 + RRF  │
  │      + Cross-Encoder Reranker   │
  └─────────────────────────────────┘
        ↓
  Groq LLM (llama-3.3-70b-versatile)
        ↓
  Answer + Sources + Voice Output
```

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| **Hybrid Search** | Dense embeddings + BM25 keyword search merged via RRF |
| **Reranking** | Cross-encoder reranker for precise result ordering |
| **Agentic Routing** | LLM classifies queries → db / compare / web / chitchat |
| **Query Rewriting** | Follow-up questions resolved using conversation memory |
| **Multi-step Compare** | Compares multiple companies with parallel retrievals |
| **Voice I/O** | Speech-to-text input + gTTS text-to-speech output |
| **Resume Analyzer** | Upload resume → get personalized eligibility report |
| **Web Search** | DuckDuckGo fallback for current/live information |
| **Evaluation** | Custom RAGAS-style metrics: Faithfulness, Relevancy, Correctness |

---

## 📁 Project Structure

```
RAGPlacementAssistant/
├── agent/
│   ├── agent.py              # Main orchestration + memory
│   ├── router.py             # LLM-based query classification
│   ├── query_transformer.py  # Query rewriting + expansion
│   └── memory.py             # Conversation history (last 5 turns)
├── app/
│   ├── ui.py                 # Streamlit UI (chat + resume tabs)
│   ├── rag_pipeline.py       # RAG answer generation
│   ├── llm.py                # Groq LLM client
│   ├── prompts.py            # RAG + evaluation prompts
│   └── resume_analyzer.py    # Resume parsing + eligibility check
├── src/
│   ├── ingestion/
│   │   ├── pdf_extractor.py  # Multi-PDF extraction (pdfplumber)
│   │   ├── text_cleaner.py   # PDF noise removal
│   │   └── deduplicator.py   # MD5-based chunk deduplication
│   ├── chunking/
│   │   └── chunk_generator.py # Fixed-size chunks with overlap + metadata
│   ├── embeddings/
│   │   └── build_index.py    # Batch embed + store in ChromaDB
│   └── retrieval/
│       ├── retriever.py      # Dense vector retrieval
│       ├── bm25_retriever.py # BM25 keyword retrieval
│       ├── reranker.py       # Cross-encoder reranking
│       └── hybrid_retriever.py # RRF fusion pipeline
├── voice/
│   └── voice_output.py       # gTTS text-to-speech
├── tools/
│   └── web_search.py         # DuckDuckGo + LLM summarization
├── evaluation/
│   ├── eval_dataset.json     # 20 Q&A pairs with ground truth
│   ├── evaluator.py          # Custom RAG metrics evaluator
│   └── eval_report.py        # Formatted evaluation report
├── docs/
│   └── architecture.html     # System architecture diagram
├── data/
│   ├── raw/                  # Source PDFs
│   ├── processed/            # Extracted per-page JSON
│   └── chunks/               # Final chunks.json
└── chroma_db/                # Persistent vector store
```

---

## 🚀 Setup

### 1. Clone and create virtual environment
```bash
git clone https://github.com/YOUR_USERNAME/RAGPlacementAssistant.git
cd RAGPlacementAssistant
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Set up environment variables
Create a `.env` file in project root:
```
GROQ_API_KEY=your_groq_api_key_here
```

Get a free Groq API key at [console.groq.com](https://console.groq.com)

### 4. Add your PDFs
```
data/raw/
├── your_placement_doc.pdf
├── company_prep_guide.pdf
└── ...
```

### 5. Run ingestion pipeline
```bash
python src\ingestion\pdf_extractor.py
python src\chunking\chunk_generator.py
python src\embeddings\build_index.py
```

### 6. Launch the app
```bash
streamlit run app\ui.py
```

---

## 📊 Evaluation

Run the evaluation suite to measure RAG quality:

```bash
python -m evaluation.evaluator
python -m evaluation.eval_report
```

**Metrics measured:**
- **Faithfulness** — Is the answer grounded in retrieved context?
- **Answer Relevancy** — Does the answer address the question?
- **Correctness** — Does the answer match the ground truth?
- **Context Relevance** — Are the retrieved chunks useful?

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| LLM | Groq (llama-3.3-70b-versatile) |
| Embeddings | sentence-transformers/all-MiniLM-L6-v2 |
| Vector DB | ChromaDB |
| Keyword Search | rank-bm25 |
| Reranker | cross-encoder/ms-marco-MiniLM-L-6-v2 |
| PDF Extraction | pdfplumber, PyMuPDF |
| UI | Streamlit |
| Voice Input | SpeechRecognition, streamlit-mic-recorder |
| Voice Output | gTTS |
| Web Search | ddgs (DuckDuckGo) |

---

## 📈 Phases Completed

- ✅ **Phase 1** — Core RAG pipeline (PDF ingestion → ChromaDB → LLM)
- ✅ **Phase 2** — Hybrid search (Dense + BM25 + RRF + Reranking)
- ✅ **Phase 3** — Agentic routing, query rewriting, conversation memory
- ✅ **Phase 4** — Voice I/O, resume analyzer, tabbed UI
- ✅ **Phase 5** — Custom RAG evaluation with 20 Q&A ground truth pairs
- ✅ **Phase 6** — Architecture diagram, documentation, polish

---

## 👨‍💻 Author

Built as an advanced RAG project for placement assistance.