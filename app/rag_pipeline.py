import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT_DIR))

from src.retrieval.retriever import retrieve
from app.prompts import RAG_PROMPT
from app.llm import generate_response


def build_context(results):
    documents = results["documents"][0]
    return "\n\n".join(documents)


def generate_answer(question):

    results = retrieve(question)

    context = build_context(results)

    prompt = RAG_PROMPT.format(
        context=context,
        question=question
    )

    answer = generate_response(prompt)

    return {
        "answer": answer,
        "sources": results["documents"][0]
    }