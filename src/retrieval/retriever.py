import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(ROOT_DIR))

import chromadb
from sentence_transformers import SentenceTransformer

# ── Config ─────────────────────────────────────────────────────────────────────
CHROMA_PATH     = str(ROOT_DIR / "chroma_db")
MODEL_NAME      = "sentence-transformers/all-MiniLM-L6-v2"
COLLECTION_NAME = "placement_assistant"

# ── Singletons (loaded once, reused) ───────────────────────────────────────────
_client     = None
_collection = None
_model      = None


def get_client():
    global _client
    if _client is None:
        _client = chromadb.PersistentClient(path=CHROMA_PATH)
    return _client


def get_collection():
    global _collection
    if _collection is None:
        _collection = get_client().get_collection(name=COLLECTION_NAME)
    return _collection


def get_model():
    global _model
    if _model is None:
        print("Loading Embedding Model...")
        _model = SentenceTransformer(MODEL_NAME)
    return _model


# ── Core retrieve function ─────────────────────────────────────────────────────
def retrieve(query: str, top_k: int = 10) -> dict:
    """
    Dense vector retrieval from ChromaDB.

    Used internally by hybrid_retriever.py as one of two
    retrieval signals (the other being BM25).

    Args:
        query  : user query string
        top_k  : number of results to return (default 10 for hybrid)

    Returns:
        Raw ChromaDB result dict:
        {
            "ids":       [[str, ...]],
            "documents": [[str, ...]],
            "metadatas": [[dict, ...]],
            "distances": [[float, ...]]
        }
    """
    model      = get_model()
    collection = get_collection()

    query_embedding = model.encode(query).tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        include=["documents", "metadatas", "distances"]
    )

    return results


# ── Quick test ─────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    test_queries = [
        "Which company offers highest package?",
        "TCS CGPA eligibility criteria",
        "Amazon interview preparation C++",
    ]

    for q in test_queries:
        print(f"\nQuery: {q}")
        print("-" * 50)
        results = retrieve(q, top_k=3)

        for i, (doc, meta, dist) in enumerate(zip(
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0]
        ), 1):
            print(f"Result {i} | Distance: {dist:.4f} | "
                  f"Source: {meta['source']} | Page: {meta['page']}")
            print(doc[:200])
            print()