# ontology-vs-fritekst

Micro-experiment: does an ontology help an AI agent make more correct and consistent decisions than raw data with rules written as free text?

## Hypothesis

In organisations where the same terms mean different things in different systems, an agent with access to a semantic layer built on an ontology makes more correct and more consistent decisions than an agent that reads the raw data with the same rules written as free text.

## Domain

A fictive Danish VVS (plumbing) wholesaler. 10 products, 3 customers, 3 business rules. Data and questions are in Danish; code and comments in English.

## Files

| File | Used by | Content |
|---|---|---|
| `data/erp.csv` | Agent A | ERP export. `;`-separated. `active` = J/N means **in stock**, not "may be sold". ERP numbers (`ERP-…`). |
| `data/catalogue.csv` | Agent A | Catalogue. `,`-separated. `status` = aktiv/udgået (may be sold / discontinued), replacements, gas authorisation, drinking-water approval. Catalogue numbers (`VK-…`). |
| `data/customers.csv` | Agent A | Customers, type, authorisation. |
| `vvs.ttl` | Agent B | Ontology + the same facts as RDF/Turtle. ERP and catalogue numbers are linked with `owl:sameAs`. `:inStock` and `:sellable` are separate properties. |
| `instructions.md` | Both agents | Shared instructions: role, use only the given data, answer format. |
| `policy.md` | Both agents | The three business rules as free text. |
| `questions.json` | Harness | 10 questions, the answer key (`expected`), and the answer format. The `tests` field is for humans only and must never be sent to the agents. |

`vvs.owl` is not used by the harness.

Do not edit the data files without being asked: they are the experimental material, and the traps in them are deliberate.

## The two conditions

- **Agent A:** system prompt = shared instructions + `policy.md` + the three CSV files as text.
- **Agent B:** system prompt = shared instructions + `policy.md` + `vvs.ttl` as text.

Everything else must be identical: model, effort, max tokens, shared instructions, question wording. No tools for either agent; all data is in the prompt. The only difference between conditions is the data section.

Known, intended asymmetry: the ERP↔catalogue link (`owl:sameAs`) is the one fact B gets that A must work out itself. Making such links explicit is the work an ontology does, so it is part of what is tested.

## Answer format

Each agent must end its answer with a JSON object:

```json
{"decision": "sell" | "refuse" | "offer_replacement",
 "product": "VK-…" | null,
 "rule": "gas" | "drinking_water" | "discontinued" | null,
 "facts_used": ["…"]}
```

`product` is always a catalogue number (`VK-…`), null on refuse. Free-text reasoning before the JSON is allowed and should be logged.

## Working agreement: build in small steps, author in the loop

The author wants to review and understand every step. Do not build the whole harness at once.

- Work on **one numbered step below at a time**. Do not start the next step until the author says so.
- Before writing code for a step, describe in a few lines what you will do and wait for a go-ahead.
- After each step, stop. Summarise what you changed and how to try it, then wait for review.
- Keep each change small enough to read in a few minutes. If a step turns out bigger, split it and ask.
- Do not make API calls that cost money (e.g. a full 100-call run) without asking first. Suggest a single test call before a full run.
- Do not commit or push unless asked.
- If something in the design looks wrong or unclear, ask instead of deciding silently.

## The harness (to build, step by step)

A Python script that:

1. Loads the files and builds the two system prompts.
2. Runs each of the 10 questions 5 times per condition (100 API calls) via the Anthropic API.
3. Logs every raw response (full text + parsed JSON + metadata: condition, question id, run, model, timestamp) to `results/<run-id>/raw.jsonl` **before** scoring.
4. Scores:
   - **Correctness:** `decision` and `product` both equal the key.
   - **Consistency:** number of distinct `(decision, product)` pairs per question across the 5 runs (1 = fully consistent).
   - **Traceability:** `rule` equals the key's rule (scored separately from correctness).
   - Parse failures are counted and reported, not silently dropped.
5. Prints a results table per condition and per question, and writes it to `results/<run-id>/summary.md`.

Conventions:
- API key in `.env` as `ANTHROPIC_API_KEY`, loaded with `python-dotenv`. Never commit `.env`.
- Model, effort and max tokens set in one config place, used by both conditions.
- Keep it simple: one script or a few small modules, no framework.
- Scratch runs go in `results/scratch/` (gitignored); final runs are committed.

## Author context

The author is a lecturer and researcher in software studies. The project is part of a research project on knowledge graphs, genAI adoption in small and medium-sized companies, and semantic modelling as a developer skill. Keep code readable; it may be used as teaching material.
