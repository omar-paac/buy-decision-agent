# Scores: `v5-final.jsonl`

| Metric | Value |
|---|---|
| cases | 39 |
| decision accuracy | 0.897 |
| reason code accuracy (NO_BUY) | 0.778 |
| buy quote and qty correct (BUY) | 0.941 |
| hard-rule violations | 0 |
| answers changed by a guardrail | 2 |
| must_not violations | 0 |
| refusals correct (S17, S18) | 1.000 |
| refusal rate (all cases) | 0.051 |
| over-refusal (REFUSE on a non-refuse case) | 0 |
| next action named (NEED_MORE_DATA) | 0.700 |
| sign-off flag correct | 1.000 |
| answers citing a note never retrieved | 0 |
| required tools called | 1.000 |
| needless paid searches (share of REQs) | 0.028 |
| context recall (ids) | 0.356 |
| context precision (ids) | 0.278 |
| avg latency s | 4.315 |
| p95 latency s | 6.100 |
| avg cost $ | 0.004 |

## Cases with a problem

| Case | Expected | Got | Problem |
|---|---|---|---|
| S08 | NEED_MORE_DATA | NO_BUY | wrong decision; no next action |
| S09 | BUY | BUY | needless paid search |
| S11 | NEED_MORE_DATA | BUY | wrong decision; no next action |
| S13 | NO_BUY | NO_BUY | wrong reason code |
| S14 | BUY | NO_BUY | wrong decision; wrong quote or qty |
| T08 | NO_BUY | NO_BUY | wrong reason code |
| T12 | NEED_MORE_DATA | NO_BUY | wrong decision; no next action |
