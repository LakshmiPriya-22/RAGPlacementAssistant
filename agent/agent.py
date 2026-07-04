from agent.router import route_query
from app.rag_pipeline import generate_answer
from tools.web_search import web_search


def run_agent(query):

    tool = route_query(query)

    if tool == "db":

        result = generate_answer(query)

        return {
            "tool": "Database (ChromaDB)",
            "answer": result["answer"]
        }

    else:

        result = web_search(query)

        return {
            "tool": "Web Search",
            "answer": result
        }