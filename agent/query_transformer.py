import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT_DIR))

from app.llm import generate_response


# ── Prompts ────────────────────────────────────────────────────────────────────

REWRITE_PROMPT = """You are a query rewriter for a placement assistant chatbot.

Given the conversation history and a follow-up question, rewrite the question 
to be fully self-contained and specific — as if there were no prior conversation.

Rules:
- Replace pronouns (it, they, that company) with actual names from history
- Add relevant context from history (CGPA, company name, role)
- Keep it concise — one clear question
- If the question is already clear and standalone, return it unchanged
- Return ONLY the rewritten question, nothing else

Conversation History:
{history}

Follow-up Question: {question}

Rewritten Question:"""


EXPAND_PROMPT = """You are a search query expander for a placement assistant.

Given a user question, generate 2 alternative phrasings that mean the same thing.
These will be used to retrieve more relevant documents.

Rules:
- Keep alternatives concise (under 15 words each)
- Use different keywords/synonyms
- Focus on placement domain terms
- Return ONLY the 2 alternatives, one per line, no numbering or bullets

Question: {question}

Alternatives:"""


# ── Functions ──────────────────────────────────────────────────────────────────

def rewrite_query(question: str, history_text: str) -> str:
    """
    Rewrite a follow-up question using conversation history.

    Example:
        history : "User: Tell me about TCS. Assistant: TCS requires 7.5 CGPA."
        question: "What about their package?"
        output  : "What is the salary package offered by TCS?"
    """
    if not history_text:
        return question  # no history → nothing to rewrite

    prompt   = REWRITE_PROMPT.format(
        history=history_text,
        question=question
    )
    rewritten = generate_response(prompt).strip()

    # Safety: if LLM returns something too long or weird, fall back
    if len(rewritten) > 300 or "\n" in rewritten:
        return question

    print(f"  [Query Transformer] '{question}' → '{rewritten}'")
    return rewritten


def expand_query(question: str) -> list[str]:
    """
    Generate alternative phrasings of the query for better retrieval coverage.

    Example:
        input : "Which company has highest salary?"
        output: ["Top paying company in placements",
                 "Maximum LPA package offered by recruiter"]
    """
    prompt      = EXPAND_PROMPT.format(question=question)
    response    = generate_response(prompt).strip()
    alternatives = [
        line.strip()
        for line in response.split("\n")
        if line.strip() and len(line.strip()) > 5
    ][:2]   # take max 2

    return alternatives


# ── Quick test ─────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    # Test rewrite
    history = """User: Tell me about TCS placement.
Assistant: TCS requires minimum 7.5 CGPA, no backlogs, and offers 4.1 LPA package."""

    followups = [
        "What about their interview process?",
        "Is the bond mandatory?",
        "How does it compare to Infosys?",
        "What is Amazon's package?"    # standalone — should stay unchanged
    ]

    print("=" * 60)
    print("QUERY REWRITING TEST")
    print("=" * 60)
    for q in followups:
        rewritten = rewrite_query(q, history)
        print(f"Original : {q}")
        print(f"Rewritten: {rewritten}")
        print()

    # Test expansion
    print("=" * 60)
    print("QUERY EXPANSION TEST")
    print("=" * 60)
    questions = [
        "Which company offers highest package?",
        "TCS eligibility criteria",
    ]
    for q in questions:
        alts = expand_query(q)
        print(f"Original    : {q}")
        print(f"Alternatives: {alts}")
        print()