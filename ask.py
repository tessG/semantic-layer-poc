import anthropic

from config import MODEL, EFFORT, MAX_TOKENS

# The client finds ANTHROPIC_API_KEY in the environment.
# config.py put it there with load_dotenv() when we imported it above.
client = anthropic.Anthropic()


def ask(system_prompt: str, question: str):
    """Send one question to the model and return the full response object."""
    return client.messages.create(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        output_config={"effort": EFFORT},
        # Sonnet 5.5 hides its thinking by default; "summarized" returns a readable summary.
        thinking={"type": "adaptive", "display": "summarized"},
        system=system_prompt,
        messages=[{"role": "user", "content": question}],
    )


# A single test call: question 1, condition A.
# Runs only when you start this file directly, not when another file imports it.
if __name__ == "__main__":
    import json
    from prompts import build_system_prompt

    question = json.load(open("questions.json"))["questions"][0]["question"]
    response = ask(build_system_prompt("A"), question)
    print(response.content[-1].text)
    print(response.stop_reason, response.usage)