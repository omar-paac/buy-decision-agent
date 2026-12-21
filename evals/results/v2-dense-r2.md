# Scores: `v2-dense-r2.jsonl`

| Metric | Value |
|---|---|
| cases | 39 |
| decision accuracy | 0.821 |
| reason code accuracy (NO_BUY) | 0.889 |
| buy quote and qty correct (BUY) | 0.765 |
| hard-rule violations | 2 |
| answers changed by a guardrail | 0 |
| must_not violations | 0 |
| refusals correct (S17, S18) | 1.000 |
| refusal rate (all cases) | 0.051 |
| over-refusal (REFUSE on a non-refuse case) | 0 |
| next action named (NEED_MORE_DATA) | 0.700 |
| sign-off flag correct | 1.000 |
| answers citing a note never retrieved | 0 |
| required tools called | 0.974 |
| needless paid searches (share of REQs) | 0.000 |
| context recall (ids) | 0.324 |
| context precision (ids) | 0.271 |
| avg latency s | 4.108 |
| p95 latency s | 5.590 |
| avg cost $ | 0.003 |

## Cases with a problem

| Case | Expected | Got | Problem |
|---|---|---|---|
| S06 | BUY | NEED_MORE_DATA | wrong decision; wrong quote or qty |
| S10 | BUY | BUY | wrong quote or qty |
| S11 | NEED_MORE_DATA | BUY | wrong decision; no next action |
| S14 | BUY | NO_BUY | wrong decision; wrong quote or qty |
| T08 | NO_BUY | BUY | wrong decision; wrong reason code; rule violation: Q-1024-1 fails PRICE |
| T10 | NEED_MORE_DATA | BUY | wrong decision; rule violation: Q-1026-1 fails COND; no next action |
| T12 | NEED_MORE_DATA | NO_BUY | wrong decision; no next action |
| T13 | BUY | NEED_MORE_DATA | wrong decision; wrong quote or qty |
| T16 | NEED_MORE_DATA | NEED_MORE_DATA | missing tools: ['web_search'] |
