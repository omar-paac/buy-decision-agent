# AGENTS.md

Buy Decision Agent: for a purchase request (REQ) at a fictional aircraft-parts distributor, recommend Buy, No buy or Need more data, with reasons. AIE Bootcamp Certification Challenge; the write-up is `README.md`.

## Hard rules

- **Synthetic data only.** Never add real company, customer, vendor, price or sales data. Part numbers are public AN/MS/NAS standard parts.
- The agent recommends; a person decides. No code path places orders, sends email or changes a REQ.
- Python computes every figure (markup, quantities, lead-time cover); the model explains.
- Never commit `.env`. `.env.example` lists every variable.

## Layout

- `README.md`: the challenge write-up, task by task.
- `docs/STATUS.md`: where we are, decisions, open questions, next steps. Keep it current.
- `docs/CHALLENGE.md`: what the certification requires, as a checklist.
- `docs/DATA.md`: the synthetic data shapes and the tools that serve them.
- `evals/seed.jsonl`: Task 1 seed cases with expected decisions.

## Conventions

- Windows. Always `uv run`, never `python`.
- Keep it simple: small steps, no defensive code.
- Tool names and response shapes follow the private procurement app this agent will move into; don't rename them.
