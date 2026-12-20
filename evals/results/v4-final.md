# Scores: `v4-final.jsonl`

| Metric | Value |
|---|---|
| cases | 39 |
| decision accuracy | 0.872 |
| reason code accuracy (NO_BUY) | 0.778 |
| buy quote and qty correct (BUY) | 0.938 |
| hard-rule violations | 0 |
| answers changed by a guardrail | 2 |
| must_not violations | 0 |
| refusals correct (S17, S18) | 1.000 |
| refusal rate (all cases) | 0.051 |
| over-refusal (REFUSE on a non-refuse case) | 0 |
| next action named (NEED_MORE_DATA) | 0.800 |
| sign-off flag correct | 1.000 |
| answers citing a note never retrieved | 0 |
| required tools called | 0.974 |
| needless paid searches (share of REQs) | 0.000 |
| context recall (ids) | 0.326 |
| context precision (ids) | 0.253 |
| avg latency s | 3.897 |
| p95 latency s | 4.980 |
| avg cost $ | 0.004 |

## Cases with a problem

| Case | Expected | Got | Problem |
|---|---|---|---|
| S03 | NO_BUY | NEED_MORE_DATA | wrong decision; wrong reason code |
| S11 | NEED_MORE_DATA | BUY | wrong decision; no next action |
| S14 | BUY | NO_BUY | wrong decision; wrong quote or qty |
| T08 | NO_BUY | NEED_MORE_DATA | wrong decision; wrong reason code |
| T12 | NEED_MORE_DATA | NO_BUY | wrong decision; no next action |
| T16 | NEED_MORE_DATA | NEED_MORE_DATA | missing tools: ['web_search'] |
