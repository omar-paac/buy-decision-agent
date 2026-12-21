# Scores: `v2-dense.jsonl`

| Metric | Value |
|---|---|
| cases | 39 |
| decision accuracy | 0.872 |
| reason code accuracy (NO_BUY) | 1.000 |
| buy quote and qty correct (BUY) | 0.941 |
| hard-rule violations | 2 |
| answers changed by a guardrail | 0 |
| must_not violations | 0 |
| refusals correct (S17, S18) | 1.000 |
| refusal rate (all cases) | 0.051 |
| over-refusal (REFUSE on a non-refuse case) | 0 |
| next action named (NEED_MORE_DATA) | 0.500 |
| sign-off flag correct | 1.000 |
| answers citing a note never retrieved | 0 |
| required tools called | 1.000 |
| needless paid searches (share of REQs) | 0.000 |
| context recall (ids) | 0.328 |
| context precision (ids) | 0.278 |
| avg latency s | 4.972 |
| p95 latency s | 6.890 |
| avg cost $ | 0.005 |

## Cases with a problem

| Case | Expected | Got | Problem |
|---|---|---|---|
| S08 | NEED_MORE_DATA | NO_BUY | wrong decision; no next action |
| S10 | BUY | BUY | wrong quote or qty |
| S11 | NEED_MORE_DATA | BUY | wrong decision; no next action |
| S15 | NEED_MORE_DATA | BUY | wrong decision; rule violation: the rules allow 0 units of Q-1015-1 (no sales in 3 months); no next action |
| T12 | NEED_MORE_DATA | NO_BUY | wrong decision; no next action |
| T15 | NEED_MORE_DATA | BUY | wrong decision; rule violation: the rules allow 0 units of Q-1031-1 (no sales in 3 months); no next action |
