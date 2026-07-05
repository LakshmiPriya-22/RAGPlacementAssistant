import sys
import json
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT_DIR))

RESULTS_FILE = ROOT_DIR / "evaluation" / "eval_results.json"


def print_report(results_path: str = None):
    path = results_path or str(RESULTS_FILE)

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    summary = data["summary"]
    results = data["results"]

    print(f"\n{'='*65}")
    print("       AI PLACEMENT ASSISTANT — RAG EVALUATION REPORT")
    print(f"{'='*65}")

    # ── Overall summary ────────────────────────────────────────────────────────
    print(f"\n📊 OVERALL RESULTS ({summary['total_questions']} questions)\n")
    print(f"  {'Metric':<25} {'Score':>8}  {'Rating':>10}")
    print(f"  {'-'*45}")

    metrics = [
        ("Faithfulness",      summary["avg_faithfulness"]),
        ("Answer Relevancy",  summary["avg_answer_relevancy"]),
        ("Correctness",       summary["avg_correctness"]),
        ("Context Relevance", summary["avg_context_relevance"]),
        ("Overall Average",   summary["overall_avg"]),
    ]

    for name, score in metrics:
        if score >= 0.8:
            rating = "🟢 Excellent"
        elif score >= 0.65:
            rating = "🟡 Good"
        elif score >= 0.5:
            rating = "🟠 Fair"
        else:
            rating = "🔴 Poor"
        print(f"  {name:<25} {score:>8.4f}  {rating:>10}")

    # ── Category breakdown ─────────────────────────────────────────────────────
    print(f"\n📂 RESULTS BY CATEGORY\n")

    categories = {}
    for r in results:
        cat = r.get("category", "general")
        if cat not in categories:
            categories[cat] = []
        categories[cat].append(r["avg_score"])

    print(f"  {'Category':<20} {'Questions':>10} {'Avg Score':>10}")
    print(f"  {'-'*42}")
    for cat, scores in sorted(categories.items()):
        avg = sum(scores) / len(scores)
        print(f"  {cat:<20} {len(scores):>10} {avg:>10.4f}")

    # ── Best and worst questions ───────────────────────────────────────────────
    sorted_results = sorted(results, key=lambda x: x["avg_score"], reverse=True)

    print(f"\n✅ TOP 3 BEST ANSWERS\n")
    for r in sorted_results[:3]:
        print(f"  Q: {r['question'][:60]}")
        print(f"  Score: {r['avg_score']:.4f} | "
              f"Faithful: {r['faithfulness']:.2f} | "
              f"Correct: {r['correctness']:.2f}")
        print(f"  Answer: {r['generated_answer'][:100]}...")
        print()

    print(f"\n❌ BOTTOM 3 WORST ANSWERS\n")
    for r in sorted_results[-3:]:
        print(f"  Q: {r['question'][:60]}")
        print(f"  Score: {r['avg_score']:.4f} | "
              f"Faithful: {r['faithfulness']:.2f} | "
              f"Correct: {r['correctness']:.2f}")
        print(f"  Answer: {r['generated_answer'][:100]}...")
        print(f"  Expected: {r['ground_truth'][:100]}")
        print()

    # ── Per question table ─────────────────────────────────────────────────────
    print(f"\n📋 PER QUESTION SCORES\n")
    print(f"  {'#':<4} {'Question':<40} {'Faith':>6} {'Rel':>6} "
          f"{'Corr':>6} {'Ctx':>6} {'Avg':>6}")
    print(f"  {'-'*72}")

    for r in results:
        q_short = r["question"][:38] + ".." if len(r["question"]) > 38 else r["question"]
        print(f"  {r['id']:<4} {q_short:<40} "
              f"{r['faithfulness']:>6.2f} "
              f"{r['answer_relevancy']:>6.2f} "
              f"{r['correctness']:>6.2f} "
              f"{r['context_relevance']:>6.2f} "
              f"{r['avg_score']:>6.2f}")

    print(f"\n{'='*65}")
    print("Report complete.")
    print(f"{'='*65}\n")


if __name__ == "__main__":
    print_report()