import json
from pathlib import Path

ROOT = Path(__file__).parent


def load_records(path):
    """Read raw.jsonl: one record (dict) per line."""
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def load_key():
    """Return the answer key as {question id: expected answer}."""
    questions = json.load(open(ROOT / "questions.json", encoding="utf-8"))["questions"]
    return {q["id"]: q["expected"] for q in questions}


def score_one(record, expected):
    """Score a single answer. A parse failure is never correct or traceable."""
    p = record["parsed"]
    if p is None:
        return {"parsed": False, "correct": False, "traceable": False, "pair": None}
    pair = (p.get("decision"), p.get("product"))
    return {
        "parsed": True,
        # Correctness: decision AND product must both equal the key.
        "correct": pair == (expected["decision"], expected["product"]),
        # Traceability: the rule the agent names, scored separately.
        "traceable": p.get("rule") == expected["rule"],
        "pair": pair,
    }


def score_question(records, expected):
    """Combine all runs of one question in one condition."""
    scores = [score_one(r, expected) for r in records]
    pairs = {s["pair"] for s in scores if s["parsed"]}
    return {
        "runs": len(scores),
        "correct": sum(s["correct"] for s in scores),
        "traceable": sum(s["traceable"] for s in scores),
        "parse_failures": sum(not s["parsed"] for s in scores),
        # Consistency: number of distinct (decision, product) pairs. 1 = fully consistent.
        "distinct_pairs": len(pairs),
    }


def score_run(records, key):
    """Score a whole run: {(condition, question id): result of score_question}."""
    groups = {}
    for r in records:
        groups.setdefault((r["condition"], r["question_id"]), []).append(r)
    return {
        group: score_question(rs, key[group[1]])
        for group, rs in sorted(groups.items())
    }


# Try it: python score.py               (scores the newest scratch run)
#         python score.py <run folder>  (scores that run)
if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        run_dir = Path(sys.argv[1])
    else:
        run_dir = sorted((ROOT / "results" / "scratch").iterdir())[-1]

    print("Scoring", run_dir)
    results = score_run(load_records(run_dir / "raw.jsonl"), load_key())
    for (condition, qid), result in results.items():
        print(condition, qid, result)
