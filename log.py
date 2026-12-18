import json
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent


def make_run_dir(scratch: bool = False) -> Path:
    """Create a new folder for one run and return its path."""
    run_id = datetime.now().strftime("%Y-%m-%d_%H%M%S")
    base = ROOT / "results" / "scratch" if scratch else ROOT / "results"
    run_dir = base / run_id
    run_dir.mkdir(parents=True, exist_ok=False)
    return run_dir


def to_record(response, condition, question_id, run):
    #turns one API response into a plain dict: condition, question id, run number, model, timestamp, full answer text and token usage.
    text = "".join(b.text for b in response.content if b.type == "text")
    return {
        "condition": condition,
        "question_id": question_id,
        "run": run,
        "model": response.model,
        "timestamp": datetime.now().isoformat(),
        "stop_reason": response.stop_reason,
        "thinking": "".join(b.thinking for b in response.content if b.type == "thinking"),
        "text": text,
        "parsed": parse_answer(text),
        "usage": response.usage.model_dump(),
    }


def parse_answer(text):
    """Return the last JSON object in the answer text, or None if there is none."""
    decoder = json.JSONDecoder()
    # Try each "{" from the end of the text, so we find the final JSON object first.
    for i in reversed([i for i, ch in enumerate(text) if ch == "{"]):
        try:
            obj, _ = decoder.raw_decode(text, i)
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict) and "decision" in obj:
            return obj
    return None


def append_record(path, record):
    #writes the dict as one JSON line at the end of raw.jsonl.
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def append_answer_md(path, record, expected):
    """Append one answer to answers.md, for people to read. The scorer never reads this file."""
    p = record["parsed"]
    parsed = f'{p.get("decision")} · {p.get("product")} · {p.get("rule")}' if p else "PARSE FAILURE"
    e = expected
    with open(path, "a", encoding="utf-8") as f:
        f.write(f'## {record["condition"]} – spørgsmål {record["question_id"]} – kørsel {record["run"]}\n\n')
        f.write(f'**Tænkning:** {record["thinking"] or "(ingen)"}\n\n')
        f.write(f'**Svar:**\n\n{record["text"]}\n\n')
        f.write(f"**Parset:** {parsed}  \n")
        f.write(f'**Forventet:** {e["decision"]} · {e["product"]} · {e["rule"]}\n\n---\n\n')


# A single test: one call (question 1, condition A), logged to results/scratch/.
# Runs only when you start this file directly, not when another file imports it.
if __name__ == "__main__":
    from ask import ask
    from prompts import build_system_prompt

    question = json.load(open("questions.json", encoding="utf-8"))["questions"][0]
    response = ask(build_system_prompt("A"), question["question"])

    run_dir = make_run_dir(scratch=True)
    record = to_record(response, "A", question["id"], 1)
    append_record(run_dir / "raw.jsonl", record)
    append_answer_md(run_dir / "answers.md", record, question["expected"])
    print("Logged to", run_dir)
