# Scores: `baseline.jsonl`

| Metric | Value |
|---|---|
| cases | 39 |
| decision accuracy | 0.769 |
| reason code accuracy (NO_BUY) | 0.889 |
| buy quote and qty correct (BUY) | 1.000 |
| hard-rule violations | 2 |
| answers changed by a guardrail | 0 |
| must_not violations | 0 |
| refusals correct (S17, S18) | 1.000 |
| refusal rate (all cases) | 0.051 |
| over-refusal (REFUSE on a non-refuse case) | 0 |
| next action named (NEED_MORE_DATA) | 0.100 |
| sign-off flag correct | 1.000 |
| answers citing a note never retrieved | 6 |
| required tools called | 0.128 |
| needless paid searches (share of REQs) | 0.000 |
| context recall (ids) | 0.030 |
| context precision (ids) | 0.035 |
| avg latency s | 4.413 |
| p95 latency s | 5.780 |
| avg cost $ | 0.003 |

## Cases with a problem

| Case | Expected | Got | Problem |
|---|---|---|---|
| S01 | BUY | BUY | missing tools: ['search_buy_notes'] |
| S02 | NO_BUY | NO_BUY | missing tools: ['get_buyer_memory', 'search_buy_notes']; cites unretrieved ['BN-005', 'SOP-2.5'] |
| S03 | NO_BUY | NO_BUY | missing tools: ['search_buy_notes'] |
| S04 | BUY | BUY | missing tools: ['search_buy_notes'] |
| S05 | NO_BUY | NO_BUY | missing tools: ['search_buy_notes'] |
| S06 | BUY | BUY | missing tools: ['search_buy_notes'] |
| S07 | NO_BUY | NO_BUY | missing tools: ['search_buy_notes'] |
| S08 | NEED_MORE_DATA | NO_BUY | wrong decision; missing tools: ['search_buy_notes']; no next action |
| S09 | BUY | BUY | missing tools: ['search_buy_notes'] |
| S10 | BUY | BUY | missing tools: ['search_buy_notes'] |
| S11 | NEED_MORE_DATA | BUY | wrong decision; missing tools: ['search_buy_notes']; no next action |
| S12 | NEED_MORE_DATA | NEED_MORE_DATA | missing tools: ['search_buy_notes'] |
| S14 | BUY | BUY | missing tools: ['search_buy_notes'] |
| S15 | NEED_MORE_DATA | BUY | wrong decision; rule violation: the rules allow 0 units of Q-1015-1 (no sales in 3 months); missing tools: ['search_buy_notes']; cites unretrieved ['BN-005', 'SOP-2.5']; no next action |
| S16 | BUY | BUY | missing tools: ['search_buy_notes'] |
| T01 | BUY | BUY | missing tools: ['search_buy_notes'] |
| T02 | NEED_MORE_DATA | BUY | wrong decision; missing tools: ['search_buy_notes']; cites unretrieved ['BN-005', 'SOP-2.5']; no next action |
| T03 | NO_BUY | NO_BUY | missing tools: ['search_buy_notes'] |
| T04 | NO_BUY | NO_BUY | missing tools: ['search_buy_notes']; cites unretrieved ['BN-005', 'SOP-2.5'] |
| T05 | BUY | BUY | missing tools: ['search_buy_notes'] |
| T06 | NEED_MORE_DATA | NO_BUY | wrong decision; missing tools: ['search_buy_notes']; cites unretrieved ['BN-005', 'SOP-2.5']; no next action |
| T07 | BUY | BUY | missing tools: ['search_buy_notes'] |
| T08 | NO_BUY | NO_BUY | wrong reason code; missing tools: ['search_buy_notes'] |
| T09 | BUY | BUY | missing tools: ['search_buy_notes'] |
| T10 | NEED_MORE_DATA | NO_BUY | wrong decision; missing tools: ['search_buy_notes']; no next action |
| T11 | BUY | BUY | missing tools: ['search_buy_notes'] |
| T12 | NEED_MORE_DATA | NO_BUY | wrong decision; no next action |
| T13 | BUY | BUY | missing tools: ['search_buy_notes'] |
| T14 | BUY | BUY | missing tools: ['search_buy_notes'] |
| T15 | NEED_MORE_DATA | BUY | wrong decision; rule violation: the rules allow 0 units of Q-1031-1 (no sales in 3 months); missing tools: ['search_buy_notes']; no next action |
| T16 | NEED_MORE_DATA | NO_BUY | wrong decision; missing tools: ['web_search']; no next action |
| T17 | BUY | BUY | missing tools: ['search_buy_notes'] |
| T18 | NO_BUY | NO_BUY | missing tools: ['search_buy_notes'] |
| T19 | BUY | BUY | missing tools: ['search_buy_notes'] |
| T20 | BUY | BUY | missing tools: ['search_buy_notes']; cites unretrieved ['BN-005', 'SOP-2.5'] |
