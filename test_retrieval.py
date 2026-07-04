
from src.retrieval.retriever import retrieve


query = "Which company offers highest package?"

results = retrieve(query)

print(results)
