import sys
import json
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(ROOT_DIR))

import chromadb
from sentence_transformers import SentenceTransformer

CHROMA_PATH     = str(ROOT_DIR / "chroma_db")
CHUNKS_FILE     = ROOT_DIR / "data" / "chunks" / "chunks.json"
COLLECTION_NAME = "placement_assistant"
MODEL_NAME      = "sentence-transformers/all-MiniLM-L6-v2"


def build_index():
    if not CHUNKS_FILE.exists():
        print(f"❌ chunks.json not found at {CHUNKS_FILE}")
        print("Run chunking.py first.")
        return

    with open(CHUNKS_FILE, "r", encoding="utf-8") as f:
        chunks = json.load(f)

    print(f"Loaded {len(chunks)} chunks.")
    print("Loading embedding model...")

    model  = SentenceTransformer(MODEL_NAME)
    client = chromadb.PersistentClient(path=CHROMA_PATH)

    # Delete old collection so we don't accumulate stale data
    try:
        client.delete_collection(name=COLLECTION_NAME)
        print("Deleted old collection.")
    except Exception:
        pass

    collection = client.get_or_create_collection(name=COLLECTION_NAME)

    print("Generating embeddings and storing in ChromaDB...")

    # Process in batches of 50 to avoid memory spikes
    batch_size = 50
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i: i + batch_size]

        ids        = [c["id"]       for c in batch]
        texts      = [c["text"]     for c in batch]
        metadatas  = [c["metadata"] for c in batch]
        embeddings = model.encode(texts).tolist()

        collection.add(
            ids        = ids,
            embeddings = embeddings,
            documents  = texts,
            metadatas  = metadatas
        )

        print(f"  Stored chunks {i+1} to {min(i+batch_size, len(chunks))}...")

    print(f"\n✅ Done. {collection.count()} chunks stored in ChromaDB.")


if __name__ == "__main__":
    build_index()