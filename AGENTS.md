# AGENTS.md

Buy Decision Agent: for a purchase request (REQ) at a fictional aircraft-parts distributor, recommend Buy, No buy or Need more data, with reasons. AIE Bootcamp Certification Challenge; the write-up is `README.md`.

**Start each session** by reading `docs/STATUS.md` (where we are, decisions, what's next), then `docs/CHALLENGE.md` (what the certification requires).

## Hard rules

- **Synthetic data only.** Never add real company, customer, vendor, price or sales data. Part numbers are public AN/MS/NAS standard parts.
- The agent recommends; a person decides. No code path places orders, sends email or changes a REQ.
- Python computes every figure (markup, quantities, lead-time cover); the model explains.
- Never commit `.env`. `.env.example` holds placeholders only (added 2026-12-21 for the brief); never put a real key in it, and scan each commit's diff for key patterns before committing.

## Commands

- `uv sync`, then `uv run uvicorn app.main:app --reload`: the app at http://localhost:8000 (needs a `.env`; README "Run it").
- `uv run pytest`: the tests, no API calls. Run them after every change.
- `uv run python -m evals.run --out evals/results/<name>.jsonl`, then `evals.score`, `evals.judge`, `evals.compare` on that file: an eval run (the run calls OpenAI and Tavily, about $0.15 for 39 cases; the judge adds its own OpenAI calls).
- `uv run python -m evals.probes --out evals/results/probes.jsonl`: the guardrail probes. `uv run python -m evals.judge_check agree evals/results/baseline.jsonl`: judge agreement with the hand labels.
- Deploys: Render redeploys only by hand (service → Manual Deploy → Deploy latest commit), never on push.

## Layout

- `README.md`: the challenge write-up, task by task.
- `docs/STATUS.md`: where we are, decisions, open questions, next steps. Keep it current.
- `docs/CHALLENGE.md`: what the certification requires, as a checklist.
- `docs/DATA.md`: the synthetic data shapes and the tools that serve them.
- `docs/RETRIEVAL_LABELS.md`: how `relevant_docs` were labelled, one row per case.
- `evals/seed.jsonl`: Task 1 seed cases with expected decisions.
- `evals/testset.jsonl`: more test cases (REQ-1017..1036), same shape; with the seed set, the Task 5 test set.
- `data/*.json`: the synthetic REQs, parts, quotes, market listings, companies, buyer memory and buy notes. `data/sop.md`: the purchasing SOP.
- `app/corpus.py`: buy notes and SOP as retrieval chunks. `app/retriever.py`: the Qdrant index.
- `app/rules.py`: the buy rules in code. `app/tools.py`: the agent's seven tools. `app/agent.py`: prompt, answer schema, memory, approval step.
- `app/main.py`, `app/static/index.html`: the FastAPI app and chat page. `render.yaml`: the Render deploy.
- `evals/run.py`, `evals/score.py`, `evals/judge.py`: run the agent on the test set, exact scores, judged scores (DeepEval).
- `evals/retrieval.py`, `evals/compare.py`, `evals/probes.py`, `evals/judge_check.py`: retriever replay, before/after table, guardrail probes, judge agreement with hand labels. `evals/results/`: every run.
- `docs/FAILURES.md`: trace notes and the failure taxonomy (Task 5).
- `tests/`: run with `uv run pytest` (no API calls).

## Conventions

- Windows. Always `uv run`, never `python`.
- Keep it simple: small steps, no defensive code.
- Tool names and response shapes follow the private procurement app this agent will move into; don't rename them.
