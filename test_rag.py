from app.rag_pipeline import generate_answer

question = "Which company offers highest package?"

result = generate_answer(question)

print("\nANSWER:\n")
print(result["answer"])

print("\nSOURCES:\n")
for i, source in enumerate(result["sources"], start=1):
    print(f"\n--- Source {i} ---")
    print(source[:300])