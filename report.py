from pathlib import Path

from score import ROOT, load_key, load_records, score_run


def condition_table(results):
    """One row per condition: totals over all its questions and runs."""
    lines = [
        "| Condition | Correct | Traceable | Parse failures | Fully consistent questions | Mean distinct pairs |",
        "|---|---|---|---|---|---|",
    ]
    for condition in sorted({c for c, _ in results}):
        rows = [r for (c, _), r in results.items() if c == condition]
        runs = sum(r["runs"] for r in rows)
        correct = sum(r["correct"] for r in rows)
        traceable = sum(r["traceable"] for r in rows)
        failures = sum(r["parse_failures"] for r in rows)
        consistent = sum(r["distinct_pairs"] == 1 for r in rows)
        mean_pairs = sum(r["distinct_pairs"] for r in rows) / len(rows)
        lines.append(
            f"| {condition} | {correct}/{runs} | {traceable}/{runs} | {failures} "
            f"| {consistent}/{len(rows)} | {mean_pairs:.2f} |"
        )
    return "\n".join(lines)


def question_table(results):
    """One row per question, the conditions side by side."""
    conditions = sorted({c for c, _ in results})
    header = ["Question"]
    for c in conditions:
        header += [f"{c} correct", f"{c} traceable", f"{c} pairs", f"{c} failures"]
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]

    for qid in sorted({q for _, q in results}):
        cells = [str(qid)]
        for c in conditions:
            r = results.get((c, qid))
            if r is None:  # this condition has no answers for this question
                cells += ["–"] * 4
            else:
                n = r["runs"]
                cells += [f'{r["correct"]}/{n}', f'{r["traceable"]}/{n}',
                          str(r["distinct_pairs"]), str(r["parse_failures"])]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def build_summary(run_dir):
    """Score a run and return the whole summary as Markdown text."""
    results = score_run(load_records(run_dir / "raw.jsonl"), load_key())
    return "\n\n".join([
        f"# Results: {run_dir.name}",
        "## Per condition",
        condition_table(results),
        "## Per question",
        question_table(results),
        "Correct = decision and product both match the key. "
        "Traceable = rule matches the key. "
        "Pairs = distinct (decision, product) pairs across runs (1 = fully consistent; "
        "parse failures not counted).",
    ]) + "\n"


# Run it: python report.py               (newest scratch run)
#         python report.py <run folder>  (that run)
if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        run_dir = Path(sys.argv[1])
    else:
        run_dir = sorted((ROOT / "results" / "scratch").iterdir())[-1]

    summary = build_summary(run_dir)
    print(summary)
    (run_dir / "summary.md").write_text(summary, encoding="utf-8")
    print("Written to", run_dir / "summary.md")
