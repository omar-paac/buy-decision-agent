# Certification Challenge: what's required

Summary of the AIE Bootcamp (Cohort 11) Certification Challenge brief, `00_Technical_Challenges/Week 5/README.md` in the AIE11 course repo (AI-Maker-Space/AIE11). The brief wins if they differ.

**Due: 4:00 PM ET, Wednesday 2026-12-23**, posted in the Maven Certification Challenge channel. Past cohorts took 20–30 hours.

## Submit

1. A public (or shared) GitHub repo with a written document (`README.md`) covering every deliverable in Tasks 1–7, and all code, including the eval harness and `AGENTS.md`.
2. A public URL to the app that works in a browser on phone and laptop.
3. A Loom video, 10 minutes or less, with a live demo.

## Grading

All 7 tasks must be complete to pass; a strong task doesn't make up for a missing one. Every numbered deliverable present, claims backed by evidence (diagrams, traces, tables), the app runs at the public URL, and eval numbers come from the real app and dataset. Optional items don't count toward passing.

## Tasks (required items)

- [ ] **1. Discover: problem, user, success criteria**
  - [x] Problem statement, one sentence, no solution implied
  - [x] Why it's a problem: who, what they're trying to do, how today, why that isn't good enough
  - [x] Current-state workflow diagram: steps, tools, where it's slow or error-prone
  - [x] Success criteria: quality bar (eval minimums), constraints (latency, cost, data sensitivity, human in the loop)
  - [x] Seed set: 15+ realistic inputs with expected outputs, incl. edge cases and some to refuse or escalate
  - [ ] Course hint: fill in the "Getting to Concreteness" form (Session 9) — Omar
- [x] **2. Design: the agent harness** (drafted 2026-12-18; check against the build) (planning, before building)
  - [x] Solution in one sentence
  - [x] Workflow vs. agent, 2–4 sentences: which parts need agent reasoning, which are fixed
  - [x] Harness spec, 1–3 sentences each: model(s) and access, framework, instructions, tools (native or MCP), context management, memory (short vs. long term, when written), control flow, human in the loop
  - [x] Agent workflow diagram for one request end to end + 1–2 paragraphs: input, decisions, retrieval, tool calls, subagents, memory reads/writes, output, human review
  - [x] Infrastructure diagram, one sentence per choice and alternatives considered: embeddings, vector DB, tracing, eval framework, UI, deployment
  - [x] Must include a memory component; must run in a browser on phone and laptop (designed; proven in Task 4)
- [x] **3. Data: context and data strategy** (drafted 2026-12-19; check against the build)
  - [x] Own data indexed for retrieval (RAG) **and** live public data through a search tool (e.g. Tavily) or external API
  - [x] Data sources: role of each and when the agent uses which
  - [x] Chunking and indexing strategy, and why it fits this data
  - [x] Data governance, 3–5 bullets: PII, who sees what, what changes for real customer data
- [x] **4. Build: end-to-end prototype** (2026-12-21)
  - [x] Agentic RAG prototype on a production-grade stack, with memory and 1+ external tool (2026-12-19, checked live)
  - [x] Public deployment (e.g. Vercel, Render, FastAPI Cloud), phone and laptop (https://buy-decision-agent.onrender.com, 2026-12-21)
  - [x] Tracing (e.g. LangSmith), with a link or screenshot of a trace showing retrieval, tools and memory (screenshot of the live REQ-1018 trace in the README, `docs/images/langsmith-trace.png`, 2026-12-21)
  - [x] README that gets a person running in under 10 minutes, `AGENTS.md`, `.env.example`, no secrets (no `.env.example`, by Omar's choice; the README's "Run it" section lists every variable instead)
- [x] **5. Evaluate: error analysis and evals** (2026-12-21)
  - [x] Test set of 30+ examples (seed set + synthetic, e.g. DeepEval Synthesizer); how generated and reviewed
  - [x] Read 20+ full traces: a note per failure, a taxonomy of 2–5 failure modes, how often each occurs (27 traces, `docs/FAILURES.md`)
  - [x] Eval harness at three levels: retrieval (contextual precision/recall), agent behavior (tool use, trajectory), end to end (faithfulness, relevancy, task completion), plus 1+ custom eval for a failure mode
  - [x] Judge validation: if using an LLM judge, hand-label 15+ examples and report agreement (17 labelled by Omar 2026-12-21: agreement 0.82, kappa 0.64)
  - [x] Average latency, cost per request, refusal rate, with the eval scores
  - [x] Conclusions against the Task 1 quality bar; biggest weaknesses
- [x] **6. Improve: evidence-driven iteration** (2026-12-19)
  - [x] 1+ advanced retrieval technique from Week 4 (hybrid, reranking, GraphRAG), and why it should help these failures (hybrid; BM25 alone retrieved best, no retriever decided better)
  - [x] 1 harness or context change aimed at a failure mode (prompt, tool descriptions, planning, subagent, memory, model, guardrail)
  - [x] Before/after table: retrieval, agent, end-to-end, custom metrics, cost, latency
  - [x] Regression check: what got worse, and why
- [x] **7. Hand off: production readiness** (2026-12-19)
  - [x] 2+ guardrails, tested (prompt injection, off-topic, actions needing approval)
  - [x] Readiness checklist, today vs. what production needs: observability and alerting, online eval or feedback, failure handling, cost controls, data access and security
  - [x] Next steps: keep, change, and why, tied to Task 5–6 evidence

Optional (not needed to pass): real-user validation and a business metric (Task 1), LLM gateway and MCP server (Task 2), latency breakdown and a P95 / cost-per-1k / refusal / eval-score scorecard (Task 5), automated evals such as `make eval` (Task 6), a one-page stakeholder readout (Task 7).
