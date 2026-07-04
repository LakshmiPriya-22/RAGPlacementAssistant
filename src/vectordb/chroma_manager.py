
import json
import chromadb

from sentence_transformers import SentenceTransformer


CHROMA_PATH = "chroma_db"

client = chromadb.PersistentClient(
    path=CHROMA_PATH
)

collection = client.get_or_create_collection(
    name="placement_assistant"
)

model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2"
)


with open("data/chunks/chunks.json", "r", encoding="utf-8") as file:

    chunks = json.load(file)


for chunk in chunks:

    embedding = model.encode(
        chunk["text"]
    ).tolist()

    collection.add(
        ids=[chunk["id"]],
        embeddings=[embedding],
        documents=[chunk["text"]],
        metadatas=[chunk["metadata"]]
    )

print("Embeddings stored successfully.")

