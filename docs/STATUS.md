# Status

## Where we are (2026-12-18)

- Task 1 drafted in `README.md`: problem, why, current-workflow diagram, success criteria, business rules. 19 seed cases in `evals/seed.jsonl`. Data shapes in `docs/DATA.md`.
- Task 2 drafted in `README.md` (harness spec, agent and infrastructure diagrams). Task 3 drafted (2026-12-19: data sources, chunking and indexing, governance). Tasks 4–7: not started. Checklist in `docs/CHALLENGE.md`.
- Synthetic data done (steps 1, 2a, 2b): 36 REQs (REQ-1001..1036) in `data/*.json`, with quotes, market listings, companies and two buyer memories. Test set: 19 seed cases (`evals/seed.jsonl`) + 20 more (`evals/testset.jsonl`, T01–T20) = 39 cases, 36 of them REQs (17 BUY, 9 NO_BUY, 10 NEED_MORE_DATA). `app/rules.py` computes trace, markup, buy qty, lead-time cover, order total and a rules-only decision; `uv run pytest` checks each REQ gives its expected decision, judgment cases aside. RAG corpus: purchasing SOP (`data/sop.md`, 22 sections) and 40 buy notes (`data/buy_notes.json`), 62 chunks via `app/corpus.py`; 38 cases name every on-topic chunk (`relevant_docs`, 122 labels, relabelled 2026-12-19; rule and table in `docs/RETRIEVAL_LABELS.md`). 43 tests pass. uv project on Python 3.13.

## Decisions (Omar, 2026-12-16)

- **The project:** for a REQ under review, recommend BUY, NO_BUY (with a reason code) or NEED_MORE_DATA (with the next action a person takes). This is "Step 5, evaluate offers" of Omar's private procurement app; this agent should later move into it.
- **All data synthetic,** including a mock parts marketplace. Tool names and response shapes follow the private app (`get_req_triage`, `find_req_vendors`) so the agent can later point at the real backend by changing a base URL.
- **Quotes arrive already logged** by Purchasing. No email reading or quote logging.
- **The agent gathers data through read-only tools** but can't get quotes itself. Quotes only come from vendors answering an RFQ a person sends, so NEED_MORE_DATA names that action (RFQ vendors X and Y, ask for the trace, pull a demand report).
- **Business rules:** price floor best cost × 1.20; buy quantity ≤ 3-month units sold (volatile, not seasonal); lead time ≤ 10 days (a vendor with stock ships in 4–5 days) unless our stock covers the wait; condition NE or NS only; full trace chain from the manufacturer to us is a must.
- **Price test (Omar, 2026-12-17):** best cost × 1.20 ≤ the lowest known competitor price, not our last sell price. We can always raise our price; what stops a sale is a main competitor selling below it. Competitor prices come from their websites or an RFQ to them (`competitor_prices` on each part). No competitor price known: the test passes (buy, raise our price, watch the sell).
- **Two more rules (Omar, 2026-12-18), for the SOP:** before a NO_BUY on price, re-check any competitor price older than 90 days (T06); a buy over $25,000 needs a manager's sign-off before the PO (T20).
- Python computes every figure; the model explains and judges the gray cases.
- **Stack (Omar, 2026-12-18):** OpenAI (`gpt-5.4-mini` agent, `text-embedding-3-small`), LangChain `create_agent`, FastAPI serving one mobile-friendly HTML page, deployed on Render. Qdrant in memory, LangSmith tracing, DeepEval + pytest, Tavily. Memory: checkpointer per thread + LangGraph store of buyer overrides; saving an override pauses for approval (`HumanInTheLoopMiddleware`). Task 6 retrieval change: hybrid (BM25 + dense, RRF), not the local reranker (2.2 GB, ~28 s/query on CPU in Week 4).
- Each marketplace search counts as a paid call; one custom eval checks for searches that weren't needed.
- Part numbers are public AN/MS/NAS standard parts, so the web search (Tavily) finds real information. Company (Cascade Aero Supply) and vendors are made up.

## Open for Omar

1. Review the SOP and buy notes (Omar, 2026-12-19): wording, and whether each lesson is how you'd really buy. Also the `relevant_docs` labels: one row per case in `docs/RETRIEVAL_LABELS.md`, "OK?" column (~15 min; Claude's judgment, not hand-checked).

Settled 2026-12-18: demand windows stay as they are: 3 months of units sold caps the buy quantity; 12 months of customer quote lines decides whether there is demand at all (so a slow mover isn't flagged as dead). × 1.20 is not the real floor and stays as is (fictional value, fine for a public repo). The `pn_match` flag stays in the rules code (safer; the buy notes explain it). The "Getting to Concreteness" form: Omar submits it.

## Next

1. ~~Task 3 (data strategy) in the README.~~ Drafted 2026-12-19.
1b. ~~Relabel `relevant_docs` to "any on-topic chunk", review table for Omar.~~ Done 2026-12-19 (`docs/RETRIEVAL_LABELS.md`).
2. Build, deploy, trace; then evals and improvement; then hand-off; then the Loom.
3. Risk to watch: 62 chunks is small. Week 4's corpus (14 chunks) saturated recall at 100% for every retriever; the look-alike notes are there to prevent that here, and recall should be checked early.

Rough plan: build by Dec 19, evals Dec 20–21, improve and hand off Dec 22, submit Dec 23.
