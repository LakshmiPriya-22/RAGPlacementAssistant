import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(ROOT_DIR))

from sentence_transformers import CrossEncoder

# Free local model — no API key needed
RERANKER_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"

_reranker = None


def get_reranker() -> CrossEncoder:
    global _reranker
    if _reranker is None:
        print("Loading reranker model...")
        _reranker = CrossEncoder(RERANKER_MODEL)
    return _reranker


def rerank(query: str, chunks: list[dict], top_k: int = 3) -> list[dict]:
    """
    Rerank a list of chunks using a cross-encoder.

    Cross-encoder reads (query, chunk_text) together — much more
    accurate than embedding similarity alone.

    Args:
        query  : user query string
        chunks : list of {"id", "text", "metadata", "score"} dicts
        top_k  : how many to return after reranking

    Returns:
        top_k chunks sorted by reranker score (highest first),
        each with an added "rerank_score" field.
    """
    reranker = get_reranker()

    # Build (query, text) pairs for the cross-encoder
    pairs  = [(query, c["text"]) for c in chunks]
    scores = reranker.predict(pairs)

    # Attach rerank score to each chunk
    for chunk, score in zip(chunks, scores):
        chunk["rerank_score"] = float(score)

    # Sort by rerank score descending
    reranked = sorted(chunks, key=lambda x: x["rerank_score"], reverse=True)

    return reranked[:top_k]


# ── Quick test ─────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    # Dummy test without full retrieval
    dummy_chunks = [
        {"id": "c1", "text": "TCS requires minimum CGPA of 7.5 and no backlogs.",
         "metadata": {"source": "test.pdf", "page": 1}, "score": 0.9},
        {"id": "c2", "text": "Amazon allows 1 backlog and minimum CGPA 6.4.",
         "metadata": {"source": "test.pdf", "page": 2}, "score": 0.8},
        {"id": "c3", "text": "Google offers 42.0 LPA package to selected candidates.",
         "metadata": {"source": "test.pdf", "page": 3}, "score": 0.7},
    ]

    query   = "What is TCS CGPA requirement?"
    results = rerank(query, dummy_chunks, top_k=2)

    print(f"\nQuery: {query}\n")
    for i, r in enumerate(results, 1):
        print(f"Result {i} | Rerank Score: {r['rerank_score']:.4f}")
        print(r["text"])
        print()