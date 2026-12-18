# Status

## Where we are (2026-12-17)

- Task 1 drafted in `README.md`: problem, why, current-workflow diagram, success criteria, business rules. 19 seed cases in `evals/seed.jsonl`. Data shapes in `docs/DATA.md`.
- Tasks 2–7: not started. Checklist in `docs/CHALLENGE.md`.
- Synthetic data, step 1 done: the 16 seed REQs (REQ-1001..1016) in `data/*.json`, with quotes, market listings, companies and one buyer memory. `app/rules.py` computes trace, markup, buy qty, lead-time cover and a rules-only decision; `uv run pytest` checks each seed REQ gives its expected decision (18 pass). uv project on Python 3.13.

## Decisions (Omar, 2026-12-16)

- **The project:** for a REQ under review, recommend BUY, NO_BUY (with a reason code) or NEED_MORE_DATA (with the next action a person takes). This is "Step 5, evaluate offers" of Omar's private procurement app; this agent should later move into it.
- **All data synthetic,** including a mock parts marketplace. Tool names and response shapes follow the private app (`get_req_triage`, `find_req_vendors`) so the agent can later point at the real backend by changing a base URL.
- **Quotes arrive already logged** by Purchasing. No email reading or quote logging.
- **The agent gathers data through read-only tools** but can't get quotes itself. Quotes only come from vendors answering an RFQ a person sends, so NEED_MORE_DATA names that action (RFQ vendors X and Y, ask for the trace, pull a demand report).
- **Business rules:** price floor best cost × 1.20; buy quantity ≤ 3-month units sold (volatile, not seasonal); lead time ≤ 10 days (a vendor with stock ships in 4–5 days) unless our stock covers the wait; condition NE or NS only; full trace chain from the manufacturer to us is a must.
- **Price test (Omar, 2026-12-17):** best cost × 1.20 ≤ the lowest known competitor price, not our last sell price. We can always raise our price; what stops a sale is a main competitor selling below it. Competitor prices come from their websites or an RFQ to them (`competitor_prices` on each part). No competitor price known: the test passes (buy, raise our price, watch the sell).
- Python computes every figure; the model explains and judges the gray cases.
- Each marketplace search counts as a paid call; one custom eval checks for searches that weren't needed.
- Part numbers are public AN/MS/NAS standard parts, so the web search (Tavily) finds real information. Company (Cascade Aero Supply) and vendors are made up.

## Open for Omar

1. Customer-demand window: 12 months (today) or 3 months like the quantity rule?
2. Is × 1.20 the real price floor? The repo is public; a made-up nearby value is fine if not.
3. Fill in the course's "Getting to Concreteness" form.
4. The rules code flags an alternate-PN quote directly (`pn_match`), so S09 isn't much of a trap if the tool returns that flag. Keep the flag (safer) and let the buy notes explain it, or leave it for the agent to notice?

## Next

1. Synthetic data, step 2: about 20 more REQs (REQ-1017+) for a 35–40 REQ test set, then 25–40 buy notes and the purchasing SOP (lessons such as "a quote far below the rest may be for an alternate PN", "Meridian resells Atlas stock").
2. Task 2 (harness design) and Task 3 (data strategy) in the README.
3. Build, deploy, trace; then evals and improvement; then hand-off; then the Loom.

Rough plan: build by Dec 19, evals Dec 20–21, improve and hand off Dec 22, submit Dec 23.
