# Status

## Where we are (2026-12-17)

- Task 1 drafted in `README.md`: problem, why, current-workflow diagram, success criteria, business rules. 19 seed cases in `evals/seed.jsonl`. Data shapes in `docs/DATA.md`.
- Tasks 2–7: not started. Checklist in `docs/CHALLENGE.md`.

## Decisions (Omar, 2026-12-16)

- **The project:** for a REQ under review, recommend BUY, NO_BUY (with a reason code) or NEED_MORE_DATA (with the next action a person takes). This is "Step 5, evaluate offers" of Omar's private procurement app; this agent should later move into it.
- **All data synthetic,** including a mock parts marketplace. Tool names and response shapes follow the private app (`get_req_triage`, `find_req_vendors`) so the agent can later point at the real backend by changing a base URL.
- **Quotes arrive already logged** by Purchasing. No email reading or quote logging.
- **The agent gathers data through read-only tools** but can't get quotes itself. Quotes only come from vendors answering an RFQ a person sends, so NEED_MORE_DATA names that action (RFQ vendors X and Y, ask for the trace, pull a demand report).
- **Business rules:** price floor best cost × 1.20; buy quantity ≤ 3-month units sold (volatile, not seasonal); lead time ≤ 10 days (a vendor with stock ships in 4–5 days) unless our stock covers the wait; condition NE or NS only; full trace chain from the manufacturer to us is a must.
- Python computes every figure; the model explains and judges the gray cases.
- Each marketplace search counts as a paid call; one custom eval checks for searches that weren't needed.
- Part numbers are public AN/MS/NAS standard parts, so the web search (Tavily) finds real information. Company (Cascade Aero Supply) and vendors are made up.

## Open for Omar

1. Customer-demand window: 12 months (today) or 3 months like the quantity rule?
2. Is × 1.20 the real price floor? The repo is public; a made-up nearby value is fine if not.
3. Fill in the course's "Getting to Concreteness" form.

## Next

1. Synthetic data: 30–40 REQs with figures, 2–6 quotes each with trace chains, mock marketplace listings, 25–40 buy notes (lessons such as "a quote far below the rest may be for an alternate PN", "Meridian resells Atlas stock"). Built around the seed cases.
2. Task 2 (harness design) and Task 3 (data strategy) in the README.
3. Build, deploy, trace; then evals and improvement; then hand-off; then the Loom.

Rough plan: build by Dec 19, evals Dec 20–21, improve and hand off Dec 22, submit Dec 23.
