import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(ROOT_DIR))

from src.retrieval.retriever     import retrieve          as dense_retrieve
from src.retrieval.bm25_retriever import BM25Retriever
from src.retrieval.reranker       import rerank

# ── Singleton BM25 (loaded once) ───────────────────────────────────────────────
_bm25 = None

def get_bm25() -> BM25Retriever:
    global _bm25
    if _bm25 is None:
        _bm25 = BM25Retriever()
    return _bm25


# ── Reciprocal Rank Fusion ─────────────────────────────────────────────────────
def reciprocal_rank_fusion(
    dense_results: list[dict],
    bm25_results:  list[dict],
    k: int = 60
) -> list[dict]:
    """
    Merge two ranked lists using Reciprocal Rank Fusion (RRF).

    RRF score = Σ 1 / (k + rank)

    A chunk appearing in rank 1 of both lists scores much higher
    than one appearing in rank 10 of only one list.
    """
    scores = {}   # chunk_id → rrf_score
    chunks = {}   # chunk_id → chunk dict

    for rank, chunk in enumerate(dense_results, start=1):
        cid = chunk["id"]
        scores[cid] = scores.get(cid, 0) + 1 / (k + rank)
        chunks[cid] = chunk

    for rank, chunk in enumerate(bm25_results, start=1):
        cid = chunk["id"]
        scores[cid] = scores.get(cid, 0) + 1 / (k + rank)
        chunks[cid] = chunk

    # Sort by fused score descending
    sorted_ids = sorted(scores, key=lambda x: scores[x], reverse=True)

    fused = []
    for cid in sorted_ids:
        c = chunks[cid].copy()
        c["rrf_score"] = scores[cid]
        fused.append(c)

    return fused


# ── Dense results → list[dict] converter ──────────────────────────────────────
def _dense_to_dicts(dense_results: dict) -> list[dict]:
    """Convert ChromaDB query result format → flat list of dicts."""
    docs      = dense_results["documents"][0]
    metadatas = dense_results["metadatas"][0]
    ids       = dense_results["ids"][0]
    distances = dense_results["distances"][0]

    return [
        {
            "id":       ids[i],
            "text":     docs[i],
            "metadata": metadatas[i],
            "score":    1 - distances[i]   # convert distance → similarity
        }
        for i in range(len(docs))
    ]


# ── Main hybrid retrieve function ──────────────────────────────────────────────
def hybrid_retrieve(query: str, top_k: int = 3) -> list[dict]:
    """
    Full Phase 2 retrieval pipeline:

    1. Dense retrieval   (ChromaDB embedding search, top 10)
    2. BM25 retrieval    (keyword search, top 10)
    3. RRF fusion        (merge both ranked lists)
    4. Reranking         (cross-encoder scores top 10 fused results)
    5. Return top_k      (default 3)

    Each returned chunk:
    {
        "id":           str,
        "text":         str,
        "metadata":     {"source": str, "page": int, "chunk_id": int},
        "rrf_score":    float,
        "rerank_score": float
    }
    """
    print(f"\n[Hybrid Retrieval] Query: {query}")

    # Step 1 — Dense retrieval
    dense_raw     = dense_retrieve(query, top_k=10)
    dense_dicts   = _dense_to_dicts(dense_raw)
    print(f"  Dense:  {len(dense_dicts)} results")

    # Step 2 — BM25 retrieval
    bm25_dicts    = get_bm25().retrieve(query, top_k=10)
    print(f"  BM25:   {len(bm25_dicts)} results")

    # Step 3 — RRF fusion
    fused         = reciprocal_rank_fusion(dense_dicts, bm25_dicts)
    print(f"  Fused:  {len(fused)} unique chunks")

    # Step 4 — Rerank top 10 fused results
    top_fused     = fused[:15]
    reranked      = rerank(query, top_fused, top_k=top_k)
    print(f"  Final:  {len(reranked)} chunks after reranking")

    return reranked


# ── Quick test ─────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    queries = [
        "Which company offers highest package?",
        "TCS eligibility criteria CGPA backlog",
        "Amazon C++ interview preparation",
    ]

    for q in queries:
        print(f"\n{'='*60}")
        results = hybrid_retrieve(q, top_k=3)
        for i, r in enumerate(results, 1):
            print(f"\n  Result {i} | Rerank: {r['rerank_score']:.4f} | "
                  f"RRF: {r['rrf_score']:.4f} | "
                  f"Source: {r['metadata']['source']} | "
                  f"Page: {r['metadata']['page']}")
            print(f"  {r['text'][:200]}")