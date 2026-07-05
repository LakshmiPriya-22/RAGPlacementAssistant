import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT_DIR))

from agent.router                    import route_query
from agent.query_transformer         import rewrite_query, expand_query
from agent.memory                    import ConversationMemory
from app.rag_pipeline                import generate_answer
from app.llm                         import generate_response
from tools.web_search                import web_search

# ── Global memory (persists across turns in one session) ───────────────────────
memory = ConversationMemory(max_turns=5)


# ── Compare prompt ─────────────────────────────────────────────────────────────
COMPARE_PROMPT = """You are an AI Placement Assistant.

Compare the companies based ONLY on the context provided below.
Structure your answer clearly with a comparison table or bullet points.
End with a recommendation based on the student's profile if mentioned.

If information for any company is missing, say so explicitly.

Context:
{context}

Question: {question}

Answer:"""


# ── Helpers ────────────────────────────────────────────────────────────────────
def _handle_db(query: str) -> dict:
    """Single RAG retrieval → LLM answer."""
    result = generate_answer(query)
    return {
        "tool":    "Database (ChromaDB + Hybrid RAG)",
        "answer":  result["answer"],
        "sources": result["sources"]
    }


def _handle_compare(query: str) -> dict:
    """
    Multi-step retrieval for comparison queries.

    Strategy:
    1. Expand query into 2 alternative phrasings
    2. Retrieve for original + alternatives
    3. Merge all contexts
    4. Single LLM call to synthesize comparison
    """
    print("  [Agent] Multi-step compare retrieval...")

    # Get 2 alternative phrasings for broader retrieval
    alternatives = expand_query(query)
    all_queries  = [query] + alternatives

    # Retrieve for each query variant
    all_chunks = []
    seen_ids   = set()

    for q in all_queries:
        result = generate_answer(q)
        for chunk_text in result["sources"]:
            # Deduplicate by text content
            if chunk_text not in seen_ids:
                seen_ids.add(chunk_text)
                all_chunks.append(chunk_text)

    # Build merged context
    context = "\n\n".join(
        f"[Source {i+1}]\n{chunk}"
        for i, chunk in enumerate(all_chunks[:6])  # cap at 6 chunks
    )

    prompt = COMPARE_PROMPT.format(
        context=context,
        question=query
    )

    answer = generate_response(prompt)

    return {
        "tool":    "Database (Multi-step Hybrid RAG)",
        "answer":  answer,
        "sources": all_chunks[:6]
    }


def _handle_web(query: str) -> dict:
    """Web search → LLM summarized answer."""
    answer = web_search(query)
    return {
        "tool":    "Web Search",
        "answer":  answer,
        "sources": []
    }


def _handle_chitchat(query: str) -> dict:
    """Direct LLM reply — no retrieval needed."""
    prompt = f"""You are a friendly AI Placement Assistant.
Answer this conversational message naturally and briefly.
If the user seems to be asking something placement-related, 
gently guide them to ask a specific placement question.

Message: {query}

Response:"""

    answer = generate_response(prompt)
    return {
        "tool":    "Direct LLM",
        "answer":  answer,
        "sources": []
    }


# ── Main agent function ────────────────────────────────────────────────────────
def run_agent(query: str) -> dict:
    """
    Full Phase 3 agent pipeline:

    1. Rewrite query using conversation memory
    2. Route to: db | compare | web | chitchat
    3. Execute appropriate handler
    4. Store turn in memory
    5. Return result

    Args:
        query: raw user input

    Returns:
        {
            "tool":             str,   # which tool was used
            "answer":           str,   # final answer
            "sources":          list,  # source chunks (if RAG)
            "rewritten_query":  str,   # query after transformation
            "route":            str    # routing decision
        }
    """
    print(f"\n{'='*60}")
    print(f"[Agent] Input: {query}")

    # Step 1 — Rewrite using memory
    history_text   = memory.get_history_text()
    rewritten      = rewrite_query(query, history_text)

    # Step 2 — Route
    route          = route_query(rewritten)

    # Step 3 — Execute
    if route == "db":
        result = _handle_db(rewritten)
    elif route == "compare":
        result = _handle_compare(rewritten)
    elif route == "web":
        result = _handle_web(rewritten)
    else:  # chitchat
        result = _handle_chitchat(rewritten)

    # Step 4 — Store in memory
    memory.add(query, result["answer"])

    # Step 5 — Return
    result["rewritten_query"] = rewritten
    result["route"]           = route

    print(f"[Agent] Route: {route} | Tool: {result['tool']}")
    print(f"{'='*60}\n")

    return result


# ── Quick test ─────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    test_conversation = [
        "Hi there!",
        "Tell me about TCS placement eligibility",
        "What about their package?",             # follow-up — needs rewrite
        "Compare it with Infosys",               # compare route
        "Which company had the latest hiring news?",  # web route
    ]

    for query in test_conversation:
        print(f"\nUser: {query}")
        result = run_agent(query)
        print(f"Tool  : {result['tool']}")
        print(f"Route : {result['route']}")
        if result['rewritten_query'] != query:
            print(f"Rewritten: {result['rewritten_query']}")
        print(f"Answer: {result['answer'][:300]}")
        print()