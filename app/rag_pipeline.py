import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT_DIR))

from src.retrieval.hybrid_retriever import hybrid_retrieve
from app.prompts                     import RAG_PROMPT
from app.llm                         import generate_response


def build_context(chunks: list[dict]) -> str:
    """
    Build context string from reranked chunks.
    Each chunk is labelled with its source and page for transparency.
    """
    parts = []
    for i, chunk in enumerate(chunks, 1):
        source = chunk["metadata"].get("source", "unknown")
        page   = chunk["metadata"].get("page",   "?")
        parts.append(
            f"[Source {i}: {source}, Page {page}]\n{chunk['text']}"
        )
    return "\n\n".join(parts)


def generate_answer(question: str) -> dict:
    """
    Full RAG pipeline:
      question → hybrid retrieval → context → LLM → answer

    Returns:
        {
            "answer":  str,
            "sources": list[str],   # raw chunk texts
            "chunks":  list[dict]   # full chunk dicts with scores
        }
    """
    # Phase 2: hybrid retrieve (dense + BM25 + rerank)
    chunks  = hybrid_retrieve(question, top_k=3)

    context = build_context(chunks)

    prompt  = RAG_PROMPT.format(
        context=context,
        question=question
    )

    answer  = generate_response(prompt)

    return {
        "answer":  answer,
        "sources": [c["text"] for c in chunks],
        "chunks":  chunks
    }