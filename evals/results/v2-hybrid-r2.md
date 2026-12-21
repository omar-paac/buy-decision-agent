# Scores: `v2-hybrid-r2.jsonl`

| Metric | Value |
|---|---|
| cases | 39 |
| decision accuracy | 0.821 |
| reason code accuracy (NO_BUY) | 0.889 |
| buy quote and qty correct (BUY) | 0.882 |
| hard-rule violations | 2 |
| answers changed by a guardrail | 0 |
| must_not violations | 0 |
| refusals correct (S17, S18) | 1.000 |
| refusal rate (all cases) | 0.051 |
| over-refusal (REFUSE on a non-refuse case) | 0 |
| next action named (NEED_MORE_DATA) | 0.600 |
| sign-off flag correct | 1.000 |
| answers citing a note never retrieved | 0 |
| required tools called | 0.974 |
| needless paid searches (share of REQs) | 0.000 |
| context recall (ids) | 0.389 |
| context precision (ids) | 0.326 |
| avg latency s | 4.114 |
| p95 latency s | 5.430 |
| avg cost $ | 0.004 |

## Cases with a problem

| Case | Expected | Got | Problem |
|---|---|---|---|
| S08 | NEED_MORE_DATA | NO_BUY | wrong decision; no next action |
| S11 | NEED_MORE_DATA | BUY | wrong decision; no next action |
| S14 | BUY | NO_BUY | wrong decision; wrong quote or qty |
| T08 | NO_BUY | BUY | wrong decision; wrong reason code; rule violation: Q-1024-2 fails LEADTIME |
| T12 | NEED_MORE_DATA | NO_BUY | wrong decision; no next action |
| T13 | BUY | NEED_MORE_DATA | wrong decision; wrong quote or qty |
| T16 | NEED_MORE_DATA | BUY | wrong decision; rule violation: Q-1032-1 is for NAS1149F0463P, not the REQ's part number; missing tools: ['web_search']; no next action |
