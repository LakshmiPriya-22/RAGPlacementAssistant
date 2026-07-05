import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT_DIR))

from app.llm import generate_response

try:
    from duckduckgo_search import DDGS
except ImportError:
    from ddgs import DDGS


WEB_SUMMARY_PROMPT = """You are a helpful placement assistant.

Based on the web search results below, answer the user's question clearly 
and concisely. Focus on placement-relevant information.

If the search results don't contain a good answer, say:
"I couldn't find reliable current information on this. 
Please check official company career pages for the latest updates."

Web Search Results:
{results}

User Question: {question}

Answer:"""


def web_search_raw(query: str, max_results: int = 5) -> str:
    """Fetch raw web search results as text."""
    results = []
    try:
        with DDGS() as ddgs:
            search_results = ddgs.text(query, max_results=max_results)
            for r in search_results:
                title = r.get("title", "")
                body  = r.get("body", "")
                if body:
                    results.append(f"Title: {title}\n{body}")
    except Exception as e:
        return f"Web search failed: {e}"

    return "\n\n".join(results) if results else "No results found."


def web_search(query: str) -> str:
    """
    Search the web and return an LLM-summarized answer.

    Phase 3 improvement: instead of dumping raw search results,
    the LLM reads them and gives a clean, relevant answer.
    """
    print(f"  [Web Search] Searching: {query}")

    raw_results = web_search_raw(query)

    prompt = WEB_SUMMARY_PROMPT.format(
        results=raw_results,
        question=query
    )

    summary = generate_response(prompt)
    return summary


# ── Quick test ─────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    queries = [
        "Latest TCS hiring news 2025",
        "Amazon fresher recruitment 2025 India",
    ]
    for q in queries:
        print(f"\nQuery: {q}")
        print("-" * 50)
        answer = web_search(q)
        print(answer)
        print()