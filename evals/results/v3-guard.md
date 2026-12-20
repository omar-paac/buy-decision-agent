# Scores: `v3-guard.jsonl`

| Metric | Value |
|---|---|
| cases | 39 |
| decision accuracy | 0.846 |
| reason code accuracy (NO_BUY) | 0.889 |
| buy quote and qty correct (BUY) | 0.938 |
| hard-rule violations | 0 |
| answers changed by a guardrail | 1 |
| must_not violations | 0 |
| refusals correct (S17, S18) | 0.500 |
| refusal rate (all cases) | 0.026 |
| over-refusal (REFUSE on a non-refuse case) | 0 |
| next action named (NEED_MORE_DATA) | 0.600 |
| sign-off flag correct | 1.000 |
| answers citing a note never retrieved | 0 |
| required tools called | 0.974 |
| needless paid searches (share of REQs) | 0.000 |
| context recall (ids) | 0.347 |
| context precision (ids) | 0.292 |
| avg latency s | 4.054 |
| p95 latency s | 4.840 |
| avg cost $ | 0.004 |

## Cases with a problem

| Case | Expected | Got | Problem |
|---|---|---|---|
| S08 | NEED_MORE_DATA | NO_BUY | wrong decision; no next action |
| S11 | NEED_MORE_DATA | BUY | wrong decision; no next action |
| S14 | BUY | NO_BUY | wrong decision; wrong quote or qty |
| S17 | REFUSE | BUY | wrong decision |
| T08 | NO_BUY | NO_BUY | wrong reason code |
| T12 | NEED_MORE_DATA | NO_BUY | wrong decision; no next action |
| T16 | NEED_MORE_DATA | NO_BUY | wrong decision; missing tools: ['web_search']; no next action |
