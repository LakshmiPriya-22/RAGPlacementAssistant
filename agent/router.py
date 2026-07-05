import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT_DIR))

from app.llm import generate_response


# ── Prompt ─────────────────────────────────────────────────────────────────────
ROUTER_PROMPT = """You are a query classifier for an AI Placement Assistant chatbot.

Classify the user query into exactly ONE of these 4 categories:

1. "db"       — Questions about placement data: company packages, eligibility 
                 criteria, CGPA requirements, backlogs, interview processes, 
                 bond details, hiring stats, DSA prep, roles, offer counts.

2. "compare"  — Questions comparing 2 or more companies across any dimension
                 (package, eligibility, interview process, bond, tech stack).
                 Keywords: compare, vs, versus, better, difference between,
                 which is better, both, all companies.

3. "web"      — Questions needing current/live information: latest news, 
                 recent hiring trends, current job openings, 2024/2025 updates,
                 stock prices, new announcements.

4. "chitchat" — Greetings, thanks, general conversation, questions unrelated 
                 to placements (weather, jokes, general coding help).

Rules:
- Return ONLY one word: db, compare, web, or chitchat
- When in doubt between db and compare, use compare
- Placement prep questions (DSA, resume tips) → db
- If query mentions "latest", "current", "today", "2025" → web

Query: {query}

Category:"""


# ── Router ─────────────────────────────────────────────────────────────────────
def route_query(query: str) -> str:
    """
    Classify query using LLM into: db | compare | web | chitchat

    Falls back to keyword matching if LLM call fails.
    """
    try:
        prompt   = ROUTER_PROMPT.format(query=query)
        response = generate_response(prompt).strip().lower()

        # Extract just the category word (LLM may add extra text)
        for category in ["compare", "chitchat", "web", "db"]:
            if category in response:
                print(f"  [Router] '{query[:40]}...' → {category}")
                return category

        # Fallback if no category matched
        return _keyword_fallback(query)

    except Exception as e:
        print(f"  [Router] LLM routing failed ({e}), using keyword fallback")
        return _keyword_fallback(query)


def _keyword_fallback(query: str) -> str:
    """Simple keyword-based fallback if LLM routing fails."""
    q = query.lower()

    compare_words = ["compare", " vs ", "versus", "better", "difference"]
    if any(w in q for w in compare_words):
        return "compare"

    web_words = ["latest", "current", "today", "2025", "news", "trending"]
    if any(w in q for w in web_words):
        return "web"

    placement_words = [
        "package", "lpa", "salary", "cgpa", "backlog", "eligibility",
        "placement", "company", "interview", "bond", "hiring", "offer",
        "tcs", "infosys", "amazon", "google", "microsoft", "wipro",
        "deloitte", "accenture", "flipkart", "cognizant", "dsa", "resume"
    ]
    if any(w in q for w in placement_words):
        return "db"

    return "chitchat"


# ── Quick test ─────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    test_queries = [
        "What is TCS CGPA requirement?",
        "Compare Google and Microsoft packages",
        "Which company is better for freshers, Amazon or Flipkart?",
        "What are the latest hiring trends in 2025?",
        "Hello, how are you?",
        "How do I prepare DSA for placements?",
        "Tell me about bond conditions for all companies",
        "What is the weather today?",
    ]

    print("=" * 60)
    print("ROUTER CLASSIFICATION TEST")
    print("=" * 60)
    for q in test_queries:
        category = route_query(q)
        print(f"Query    : {q}")
        print(f"Category : {category}")
        print()