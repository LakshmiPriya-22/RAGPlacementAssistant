# 🎓 AI Placement Assistant

An advanced RAG-based chatbot that helps engineering students 
with placement preparation — eligibility criteria, company 
packages, interview prep, and more.

## Features
- PDF ingestion pipeline with cleaning & deduplication
- ChromaDB vector store with metadata
- Groq LLM (LLaMA 3.3 70B) for answer generation
- Voice input support
- Web search fallback via DuckDuckGo

## Setup
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## Run
```bash
streamlit run app/ui.py
```

## Project Structure
- `src/ingestion/` — PDF extraction, cleaning, deduplication
- `src/chunking/` — Text chunking
- `src/embeddings/` — Embedding generation
- `src/retrieval/` — ChromaDB retrieval
- `agent/` — Query routing and agent logic
- `app/` — Streamlit UI and RAG pipeline
- `tools/` — Web search tool
- `voice/` — Voice input handling