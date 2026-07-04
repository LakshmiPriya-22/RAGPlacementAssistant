from src.embeddings.embedding_model import generate_embedding

text = "Amazon offers high salary packages"

embedding = generate_embedding(text)

print(type(embedding))
print(len(embedding))
