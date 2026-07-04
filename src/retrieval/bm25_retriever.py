import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(ROOT_DIR))

from rank_bm25 import BM25Okapi

CHUNKS_FILE = ROOT_DIR / "data" / "chunks" / "chunks.json"


def load_chunks():
    with open(CHUNKS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def tokenize(text: str) -> list[str]:
    """Simple whitespace + lowercase tokenizer."""
    return text.lower().split()


class BM25Retriever:
    def __init__(self):
        self.chunks = load_chunks()
        tokenized  = [tokenize(c["text"]) for c in self.chunks]
        self.bm25  = BM25Okapi(tokenized)

    def retrieve(self, query: str, top_k: int = 10) -> list[dict]:
        """
        Returns top_k chunks ranked by BM25 score.
        Each result: {"id", "text", "metadata", "score"}
        """
        tokens = tokenize(query)
        scores = self.bm25.get_scores(tokens)

        # Pair each chunk with its score
        scored = [
            {
                "id":       self.chunks[i]["id"],
                "text":     self.chunks[i]["text"],
                "metadata": self.chunks[i]["metadata"],
                "score":    float(scores[i])
            }
            for i in range(len(self.chunks))
        ]

        # Sort by score descending, return top_k
        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored[:top_k]


# ── Quick test ─────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    retriever = BM25Retriever()
    results   = retriever.retrieve("TCS eligibility CGPA backlog", top_k=3)

    for i, r in enumerate(results, 1):
        print(f"\nResult {i} | Score: {r['score']:.4f} | "
              f"Source: {r['metadata']['source']} | Page: {r['metadata']['page']}")
        print(r["text"][:200])