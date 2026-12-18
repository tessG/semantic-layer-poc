from pathlib import Path
import sys

# The folder this script lives in. All file paths are relative to it,
# so the script works no matter which folder you run it from.
ROOT = Path(__file__).parent

# The data each condition sees. This is the ONLY difference between
# the two conditions. The order of the files is the order in the prompt.
DATA_FILES = {
    "A": [
        ROOT / "data" / "erp.csv",
        ROOT / "data" / "catalogue.csv",
        ROOT / "data" / "customers.csv",
    ],
    "B": [
        ROOT / "vvs.ttl",
    ],
}


def read(path: Path) -> str:
    """Read a file as UTF-8 text and remove trailing whitespace."""
    return path.read_text(encoding="utf-8").rstrip()


def data_section(files: list[Path]) -> str:
    """Put each file under its own heading, with its content unchanged."""
    parts = ["# Data"]
    for path in files:
        parts.append(f"### Fil: {path.name}\n\n```\n{read(path)}\n```")
    return "\n\n".join(parts)


def build_system_prompt(condition: str) -> str:
    """Return the full system prompt for condition "A" or "B"."""
    if condition not in DATA_FILES:
        raise ValueError(f"Unknown condition: {condition!r} (use 'A' or 'B')")
    return "\n\n".join([
        read(ROOT / "instructions.md"),
        read(ROOT / "policy.md"),
        data_section(DATA_FILES[condition]),
    ])



if __name__ == "__main__":
    condition = sys.argv[1]
    prompt = build_system_prompt(condition)
    print(prompt)
    print(f"--- condition {condition}: {len(prompt)} characters ---")

