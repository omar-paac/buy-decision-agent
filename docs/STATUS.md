# Status

## Where we are (2026-12-19)

- Task 1 drafted in `README.md`: problem, why, current-workflow diagram, success criteria, business rules. 19 seed cases in `evals/seed.jsonl`. Data shapes in `docs/DATA.md`.
- Task 2 drafted in `README.md` (harness spec, agent and infrastructure diagrams). Task 3 drafted (2026-12-19: data sources, chunking and indexing, governance). Checklist in `docs/CHALLENGE.md`.
- Task 4 built and run live (2026-12-19): `app/tools.py` (seven tools), `app/retriever.py` (Qdrant in memory), `app/agent.py` (`create_agent`, structured answer, memory store, approval before saving an override, model-call limit), `app/main.py` + `app/static/index.html` (FastAPI, one mobile page), `render.yaml`. Checked in the local app: a Buy with sign-off, an override saved after approval and used on the next REQ. README Task 4 section written. **Deployed 2026-12-21** at https://buy-decision-agent.onrender.com (Render Blueprint, free plan); **first LangSmith trace recorded 2026-12-20** (REQ-1018, agent `my-buy-agent-aie11`, `local` environment); **README screenshot added 2026-12-21** (the live REQ-1018 trace, `docs/images/langsmith-trace.png`).
- Scope fix (2026-12-21): on the live app, "how can i fix my back pain?" was refused in the model's own words, with advice. Omar: never answer out of scope; reply "out of scope". Week 2's fixed decline applied: every REFUSE now gets one fixed reply in code (`NOT_IN_SCOPE`, no reasons or sources; the page label is "Out of scope"), and a web-searched Answer counts only when the question names a part number (AN/MS/NAS regex), after the model labelled "Who won the 2022 World Cup?" an Answer once. Tests first (66 pass); 12 live questions (10 out of scope or action, all the fixed reply; NAS1611-011 Answer; REQ-1001 Buy); probes 10 of 10. No full eval re-run: the change only rewrites refusal text and can only turn an Answer into a Refuse, and the one Answer case (S19) names a part number.
- Save fix (2026-12-20): demo traffic with tracing on showed the reply after an approved save was the off-topic refusal (the Answer guardrail; the save now counts as a source, tested), and the model asking to save only 3 of 7 times (routing line reworded: 9 of 9). Re-run `evals/results/v5-final`: decisions 0.90, refusals 2 of 2, 0 violations reach the buyer, P95 6.1 s, $0.004; probes 9 of 10 ("What is AN960-416?" skips the search 2 of 5 tries, before and after the fix; README next step 4). Pushed to GitHub.
- Task 7 done (2026-12-19): guardrails (no acting tools, approval before memory writes, Buy check and Answer-needs-a-source in code, request routing, injection handling, call cap), tested by scripted-model tests, the eval set and `evals/probes.py`. Final run `evals/results/v4-final`. 65 tests pass.
- Task 6 done (2026-12-19): prompt v2 + Buy guardrail, dense retriever; runs in `evals/results/v2-*` and `v3-guard`; before/after in README. 64 tests pass.
- Task 5 baseline run (2026-12-19, `evals/results/baseline.jsonl`, scores in `baseline.md`): decision accuracy 0.77 (bar 0.80), reason code 0.89, 2 hard-rule violations (bar 0), refusals 100%, p95 5.8 s, $0.003 per REQ. Main failure: the agent skips the research (`search_buy_notes` on 3 of 37 REQs). 27 traces read, five failure modes, in `docs/FAILURES.md`. Custom eval added: answers citing a note never retrieved (6). Judged metrics (`evals/judge.py`) running. Judge validation (2026-12-21): Omar hand-labelled 17 answers; agreement 0.82, kappa 0.64. 61 tests pass.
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

1. SOP read by Omar 2026-12-21: "it looked ok" (and S11 stays Need more data under SOP-3.1: "We should get more quotes"). Still open: the buy notes (Omar, 2026-12-19): wording, and whether each lesson is how you'd really buy. Also the `relevant_docs` labels: one row per case in `docs/RETRIEVAL_LABELS.md`, "OK?" column (~15 min; Claude's judgment, not hand-checked).

2. `.env` has the OpenAI and Tavily keys (2026-12-19). Tracing is set up (2026-12-20) to send every run to the LangSmith agent `my-buy-agent-aie11` on the AWS US endpoint, environment `local` here and `production` on Render; `LANGSMITH_PROJECT` is gone (beside the agent variables, the SDK traces nothing). Done 2026-12-20: the agent exists (four environments), an AWS US key is in `.env`, `LANGSMITH_TRACING=true`, and the first trace was read back through the API. Eval runs now send traces too (39 per run). `.env.example` is out of the repo and in `.gitignore` (2026-12-20, Omar's call); no commit ever held a key. The README's "Run it" section lists the variables.
5. ~~Hand-label `evals/judge_labels.md`.~~ Done 2026-12-21 (Omar, 17 rows): judge agreement 0.82, kappa 0.64; all 3 disagreements are the judge failing a right decision (S10, S17, T19). T08 relabelled fail after NOOFFER was clarified in the README and SOP ("the quotes fail on different rules"). README Task 5 §5.
3. S10 (Meridian resells Atlas): which quote should the agent buy? The rules pick Meridian at $0.20; SOP-3.2 and BN-004 say buy from Atlas direct ($0.22) "when prices allow". The case text doesn't say; the scorer leaves S10 out of the quote check until decided.
4. ~~Render.~~ Done 2026-12-21: Blueprint from `render.yaml`, keys set by Omar, live at https://buy-decision-agent.onrender.com. Checked: REQ-1001 Buy, a PO request refused, a web answer, the save approval (rejected), phone and laptop; all six requests traced to `production`. The free plan sleeps after 15 idle minutes: open the page a few minutes before the Loom.

Settled 2026-12-18: demand windows stay as they are: 3 months of units sold caps the buy quantity; 12 months of customer quote lines decides whether there is demand at all (so a slow mover isn't flagged as dead). × 1.20 is not the real floor and stays as is (fictional value, fine for a public repo). The `pn_match` flag stays in the rules code (safer; the buy notes explain it). The "Getting to Concreteness" form: Omar submits it.

## Next

1. ~~Task 3 (data strategy) in the README.~~ Drafted 2026-12-19.
1b. ~~Relabel `relevant_docs` to "any on-topic chunk", review table for Omar.~~ Done 2026-12-19 (`docs/RETRIEVAL_LABELS.md`).
2. ~~Build; one live REQ; baseline eval run; read 20+ traces; failure taxonomy.~~ Done 2026-12-19. Trace screenshot done 2026-12-21. Judge agreement done 2026-12-21.
2b. ~~Improvement (Task 6).~~ Done 2026-12-19: prompt change (search after reading, cite only retrieved ids) took decisions 0.77 → 0.80-0.87 over 6 runs; BM25 retrieves best but no retriever decides measurably better, so dense ships; a Buy guardrail in code stops hard-rule violations (0 reach the buyer in the final run). README Task 6 written.
2c. ~~Task 7.~~ Done 2026-12-19: request routing first in the prompt (S17 refused 3 of 3), a second code guardrail (an Answer needs a web search; caught a banana-bread recipe), 10 probes outside the test set (10 of 10), final run v4: decisions 0.87, 0 violations reach the buyer (2 stopped), refusals 2 of 2, P95 5.0 s, $0.004. README Task 7: guardrails table, readiness checklist, next steps.
3. Left before submission (due 4:00 PM ET, Wed 2026-12-23). Done 2026-12-21: push to GitHub, Render deploy, phone + laptop check, trace screenshot. Left, in order (who, rough time):
   - [x] Commit and push the trace screenshot and doc updates (2026-12-21).
   - [x] Hand-label the 17 rows in `evals/judge_labels.md` (Omar, 2026-12-21; the sheet has a Facts column per case).
   - [x] Judge agreement: 0.82, kappa 0.64; README Task 5 §5 and the "labels pending" lines updated (2026-12-21).
   - [ ] S10: buy Meridian at $0.20 or Atlas direct at $0.22? (Omar, 5 min; then Claude updates the case, scorer and README, 15 min).
   - [ ] A monthly budget on the OpenAI project, since the URL is public (Omar; 5 min).
   - [ ] Optional: the "Getting to Concreteness" form (a Task 1 hint in the brief, not graded) (Omar; 15–20 min). Optional: Open item 1, the SOP, buy notes and retrieval labels review (Omar; 15 min).
   - [ ] Check every numbered deliverable in Tasks 1–7 against the README (Claude drafts the check, Omar reads it; 30 min).
   - [ ] The Loom, about 7 minutes (script drafted 2026-12-21). One dry run on the live app, then record (Omar; 60–90 min). Open the page 5 minutes early: the free plan sleeps.
   - [ ] Commit and push the last changes; a Render Manual Deploy only if app code changed (Claude + Omar; 10 min).
   - [ ] Post in the Maven channel: repo link, app URL, Loom link (Omar; 10 min).

   Total: about 2.5–3 h of Omar's time (plus 35 min optional) and about 1 h 15 min of Claude's, most of it while Omar labels or records. One sitting of 3.5–4 h with a buffer for a retake.
4. Risk to watch: 62 chunks is small. Week 4's corpus (14 chunks) saturated recall at 100% for every retriever; the look-alike notes are there to prevent that here, and recall should be checked early.

Rough plan: build by Dec 19, evals Dec 20–21, improve and hand off Dec 22, submit Dec 23.
