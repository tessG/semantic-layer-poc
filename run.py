import json
import sys

from ask import ask
from config import EFFORT, MAX_TOKENS, MODEL
from log import append_answer_md, append_record, make_run_dir, to_record
from prompts import build_system_prompt
from report import build_summary
from score import ROOT

CONDITIONS = ["A", "B"]
RUNS = 5  # runs per question per condition


def run(questions, runs, scratch):
    """Ask every question `runs` times in each condition, logging each answer as it arrives."""
    run_dir = make_run_dir(scratch=scratch)

    # Save the settings next to the answers, so every run folder documents itself.
    settings = {"model": MODEL, "effort": EFFORT, "max_tokens": MAX_TOKENS,
                "runs": runs, "questions": [q["id"] for q in questions]}
    (run_dir / "settings.json").write_text(json.dumps(settings, indent=2), encoding="utf-8")

    # Build each system prompt once; it is the same for every call in a condition.
    prompts = {c: build_system_prompt(c) for c in CONDITIONS}

    total = runs * len(questions) * len(CONDITIONS)
    done = 0
    for n in range(1, runs + 1):
        for q in questions:
            for c in CONDITIONS:
                response = ask(prompts[c], q["question"])
                record = to_record(response, c, q["id"], n)
                append_record(run_dir / "raw.jsonl", record)
                append_answer_md(run_dir / "answers.md", record, q["expected"])
                done += 1
                print(f"{done}/{total}  condition {c}  question {q['id']}  run {n}")

    summary = build_summary(run_dir)
    (run_dir / "summary.md").write_text(summary, encoding="utf-8")
    print(summary)
    print("Results in", run_dir)


# python run.py         test: question 1, 1 run, both conditions (2 calls) -> results/scratch/
# python run.py --full  the experiment: all questions, RUNS runs (100 calls) -> results/
if __name__ == "__main__":
    questions = json.load(open(ROOT / "questions.json", encoding="utf-8"))["questions"]

    if "--full" in sys.argv:
        run(questions, RUNS, scratch=False)
    else:
        run(questions[:1], 1, scratch=True)
