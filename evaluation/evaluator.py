import sys
import json
import time
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT_DIR))

from app.rag_pipeline import generate_answer
from app.llm          import generate_response

# ── Metric Prompts ─────────────────────────────────────────────────────────────

FAITHFULNESS_PROMPT = """You are an evaluation judge.

Given a question, retrieved context, and an answer, rate the FAITHFULNESS of 
the answer — how well it is grounded in the context without adding outside info.

Score from 0.0 to 1.0:
- 1.0 = answer is fully supported by context, no hallucination
- 0.7 = mostly supported, minor extrapolation
- 0.5 = partially supported, some unsupported claims
- 0.2 = mostly unsupported, significant hallucination
- 0.0 = answer contradicts or ignores context completely

Question: {question}
Context: {context}
Answer: {answer}

Return ONLY a number between 0.0 and 1.0. Nothing else."""


RELEVANCY_PROMPT = """You are an evaluation judge.

Given a question and an answer, rate the ANSWER RELEVANCY — how well the 
answer addresses what was actually asked.

Score from 0.0 to 1.0:
- 1.0 = directly and completely answers the question
- 0.7 = mostly answers but missing some detail
- 0.5 = partially answers, goes off-topic somewhat
- 0.2 = barely answers, mostly irrelevant
- 0.0 = completely irrelevant to the question

Question: {question}
Answer: {answer}

Return ONLY a number between 0.0 and 1.0. Nothing else."""


CORRECTNESS_PROMPT = """You are an evaluation judge.

Given a question, the correct ground truth answer, and a generated answer,
rate the CORRECTNESS of the generated answer.

Score from 0.0 to 1.0:
- 1.0 = generated answer matches ground truth completely
- 0.7 = mostly correct, minor differences
- 0.5 = partially correct, some wrong facts
- 0.2 = mostly wrong
- 0.0 = completely wrong or contradicts ground truth

Question: {question}
Ground Truth: {ground_truth}
Generated Answer: {answer}

Return ONLY a number between 0.0 and 1.0. Nothing else."""


CONTEXT_RELEVANCE_PROMPT = """You are an evaluation judge.

Given a question and retrieved context chunks, rate the CONTEXT RELEVANCE —
how useful the retrieved context is for answering the question.

Score from 0.0 to 1.0:
- 1.0 = context contains exactly what is needed to answer
- 0.7 = context is mostly relevant, some noise
- 0.5 = context is partially relevant
- 0.2 = context is mostly irrelevant
- 0.0 = context is completely unrelated to the question

Question: {question}
Context: {context}

Return ONLY a number between 0.0 and 1.0. Nothing else."""


# ── Scoring helpers ────────────────────────────────────────────────────────────

def _score(prompt: str) -> float:
    """Call LLM and parse float score from response."""
    try:
        response = generate_response(prompt).strip()
        # Extract first float found in response
        import re
        matches = re.findall(r"\d+\.\d+|\d+", response)
        if matches:
            score = float(matches[0])
            return min(max(score, 0.0), 1.0)  # clamp to [0, 1]
        return 0.5
    except Exception as e:
        print(f"    Scoring error: {e}")
        return 0.5

COMBINED_PROMPT = """You are an evaluation judge. Score this RAG response on 4 metrics.

Question: {question}
Ground Truth: {ground_truth}
Retrieved Context: {context}
Generated Answer: {answer}

Score each metric from 0.0 to 1.0:
- Faithfulness: is answer grounded in context?
- Answer Relevancy: does answer address the question?
- Correctness: does answer match ground truth?
- Context Relevance: is retrieved context useful?

Return ONLY this JSON, nothing else:
{{"faithfulness": 0.0, "answer_relevancy": 0.0, "correctness": 0.0, "context_relevance": 0.0}}"""


def evaluate_single(question: str, ground_truth: str) -> dict:
    import re, json as j
    result  = generate_answer(question)
    answer  = result["answer"]
    context = "\n\n".join(result["sources"])

    prompt   = COMBINED_PROMPT.format(
        question=question,
        ground_truth=ground_truth,
        context=context[:1500],
        answer=answer
    )
    response = generate_response(prompt).strip()
    response = re.sub(r"```json|```", "", response).strip()

    try:
        scores = j.loads(response)
        faith  = float(scores.get("faithfulness",      0.5))
        rel    = float(scores.get("answer_relevancy",  0.5))
        corr   = float(scores.get("correctness",       0.5))
        ctx    = float(scores.get("context_relevance", 0.5))
    except Exception:
        faith = rel = corr = ctx = 0.5

    avg = round((faith + rel + corr + ctx) / 4, 4)

    return {
        "question":          question,
        "ground_truth":      ground_truth,
        "generated_answer":  answer,
        "context":           context[:500],
        "faithfulness":      round(faith, 4),
        "answer_relevancy":  round(rel,   4),
        "correctness":       round(corr,  4),
        "context_relevance": round(ctx,   4),
        "avg_score":         avg
    }
def run_evaluation(dataset_path: str, output_path: str, max_questions: int = 20):
    """
    Run evaluation on full dataset and save results to JSON.

    Args:
        dataset_path  : path to eval_dataset.json
        output_path   : path to save results JSON
        max_questions : how many questions to evaluate (default all 20)
    """
    with open(dataset_path, "r", encoding="utf-8") as f:
        dataset = json.load(f)

    dataset = dataset[:max_questions]

    print(f"\n{'='*60}")
    print(f"RAG EVALUATION — {len(dataset)} questions")
    print(f"{'='*60}\n")

    results     = []
    total_faith = 0
    total_rel   = 0
    total_corr  = 0
    total_ctx   = 0

    for i, item in enumerate(dataset, 1):
        print(f"[{i}/{len(dataset)}] {item['question'][:60]}...")

        result = evaluate_single(item["question"], item["ground_truth"])
        result["id"]       = item["id"]
        result["category"] = item.get("category", "general")

        results.append(result)

        total_faith += result["faithfulness"]
        total_rel   += result["answer_relevancy"]
        total_corr  += result["correctness"]
        total_ctx   += result["context_relevance"]

        print(f"  Faithfulness    : {result['faithfulness']:.2f}")
        print(f"  Answer Relevancy: {result['answer_relevancy']:.2f}")
        print(f"  Correctness     : {result['correctness']:.2f}")
        print(f"  Context Relevance: {result['context_relevance']:.2f}")
        print(f"  Avg Score       : {result['avg_score']:.2f}\n")

    n = len(results)
    summary = {
        "total_questions":    n,
        "avg_faithfulness":   round(total_faith / n, 4),
        "avg_answer_relevancy": round(total_rel / n, 4),
        "avg_correctness":    round(total_corr / n, 4),
        "avg_context_relevance": round(total_ctx / n, 4),
        "overall_avg":        round(
            (total_faith + total_rel + total_corr + total_ctx) / (n * 4), 4
        )
    }

    output = {
        "summary": summary,
        "results": results
    }

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)

    print(f"\n{'='*60}")
    print("EVALUATION SUMMARY")
    print(f"{'='*60}")
    print(f"Faithfulness     : {summary['avg_faithfulness']:.4f}")
    print(f"Answer Relevancy : {summary['avg_answer_relevancy']:.4f}")
    print(f"Correctness      : {summary['avg_correctness']:.4f}")
    print(f"Context Relevance: {summary['avg_context_relevance']:.4f}")
    print(f"Overall Score    : {summary['overall_avg']:.4f}")
    print(f"\nResults saved to: {output_path}")

    return output


# ── Entry point ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    DATASET = str(ROOT_DIR / "evaluation" / "eval_dataset.json")
    OUTPUT  = str(ROOT_DIR / "evaluation" / "eval_results.json")

    run_evaluation(DATASET, OUTPUT, max_questions=20)