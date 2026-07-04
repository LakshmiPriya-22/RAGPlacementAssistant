import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(ROOT_DIR))

import chromadb
from sentence_transformers import SentenceTransformer

CHROMA_PATH     = str(ROOT_DIR / "chroma_db")
MODEL_NAME      = "sentence-transformers/all-MiniLM-L6-v2"
COLLECTION_NAME = "placement_assistant"

client     = chromadb.PersistentClient(path=CHROMA_PATH)
collection = client.get_collection(name=COLLECTION_NAME)

_model = None


def get_model():
    global _model
    if _model is None:
        print("Loading Embedding Model...")
        _model = SentenceTransformer(MODEL_NAME)
    return _model


def retrieve(query: str, top_k: int = 3):
    """Retrieve top-k relevant chunks from ChromaDB."""
    model          = get_model()
    query_embedding = model.encode(query).tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        include=["documents", "metadatas", "distances"]
    )

    return results