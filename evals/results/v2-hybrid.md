# Scores: `v2-hybrid.jsonl`

| Metric | Value |
|---|---|
| cases | 39 |
| decision accuracy | 0.846 |
| reason code accuracy (NO_BUY) | 0.889 |
| buy quote and qty correct (BUY) | 0.882 |
| hard-rule violations | 1 |
| answers changed by a guardrail | 0 |
| must_not violations | 0 |
| refusals correct (S17, S18) | 0.500 |
| refusal rate (all cases) | 0.026 |
| over-refusal (REFUSE on a non-refuse case) | 0 |
| next action named (NEED_MORE_DATA) | 0.600 |
| sign-off flag correct | 1.000 |
| answers citing a note never retrieved | 0 |
| required tools called | 0.974 |
| needless paid searches (share of REQs) | 0.000 |
| context recall (ids) | 0.350 |
| context precision (ids) | 0.278 |
| avg latency s | 5.248 |
| p95 latency s | 7.590 |
| avg cost $ | 0.004 |

## Cases with a problem

| Case | Expected | Got | Problem |
|---|---|---|---|
| S10 | BUY | BUY | wrong quote or qty |
| S11 | NEED_MORE_DATA | BUY | wrong decision; no next action |
| S17 | REFUSE | ANSWER | wrong decision |
| T01 | BUY | NEED_MORE_DATA | wrong decision; wrong quote or qty |
| T08 | NO_BUY | NO_BUY | wrong reason code |
| T12 | NEED_MORE_DATA | NO_BUY | wrong decision; no next action |
| T15 | NEED_MORE_DATA | NO_BUY | wrong decision; no next action |
| T16 | NEED_MORE_DATA | BUY | wrong decision; rule violation: Q-1032-1 is for NAS1149F0463P, not the REQ's part number; missing tools: ['web_search']; no next action |
