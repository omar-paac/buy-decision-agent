# Retrieval labels: which chunks answer each case

`expected.relevant_docs` in `evals/*.jsonl` is the ground truth for the retrieval evals (Task 5). This file says how the labels were made and lists them for review.

**Rule (relabelled 2026-12-19).** A chunk is labelled relevant to a case when a buyer deciding the case would want it in front of them:

1. the SOP section(s) whose rule decides the answer, and
2. every buy note that teaches the same lesson, whichever way it went (BN-024, a lot that fit within demand, is relevant to S03, a lot that doesn't).

A note that only shares the part, the vendor or the words is **not** relevant. These are the look-alikes the corpus was built with: BN-040 (Brightwater *with* stock) is not relevant to T02 (Brightwater *without*), and BN-031 (a clean Osprey Lane trace) is not relevant to the broken-trace cases.

The first labels (step 2b) named only the chunks that change the answer; recall against them rewarded a retriever for one chunk out of several equally on-topic ones. Labels are Claude's judgment; **Omar reviews them** (column "OK?").

**Bold** = added in the relabel. 38 cases are labelled (S19, a public part lookup, needs the web, not the corpus).

| Case | Expected | What decides it | Relevant chunks | OK? |
|---|---|---|---|---|
| S01 | BUY | price passes, qty within 3-mo demand | **SOP-2.1, SOP-2.3** | |
| S02 | NO_BUY PRICE | $7.32 floor above Stellan's fresh $7.00 | **SOP-2.1, SOP-2.2** (stale check before a price no-buy), **BN-027** (check both competitors), **BN-039** (a recent Stellan price can be trusted) | |
| S03 | NO_BUY QTY | lot of 2000 vs 100 sold in 3 months | **SOP-2.3, BN-021** (box over demand failed), **BN-024** (lot that fit) | |
| S04 | BUY | buy 120, not 300 | **SOP-2.3** | |
| S05 | NO_BUY LEADTIME | 45 days, no stock to cover | **SOP-2.4, BN-001, BN-028, BN-035** (stock covering a long wait, both ways) | |
| S06 | BUY | stock covers the 30-day wait | **SOP-2.4, BN-001, BN-028, BN-035** | |
| S07 | NO_BUY COND | no trace at all (Osprey Lane) | SOP-2.7, **SOP-5.2** (surplus trace), BN-032 | |
| S08 | NEED_MORE_DATA | trace on request | SOP-2.7, BN-030 | |
| S09 | BUY | $0.70 quote is AN6289-4A | SOP-2.8, BN-002, **BN-012** (superseding PN doesn't count either) | |
| S10 | BUY | Meridian resells Atlas | SOP-3.2, BN-003, BN-004 | |
| S11 | NEED_MORE_DATA | one quote at the floor, 3 vendors not asked | SOP-3.1, **SOP-3.3** (when to search), BN-017, **BN-033** (one quote is enough once all are asked) | |
| S12 | NEED_MORE_DATA | no quotes; RFQ the listed vendors | **SOP-3.3, SOP-3.4** (who to RFQ) | |
| S13 | NO_BUY NOOFFER | A fails price, B has a trace gap | **SOP-1.3** (NOOFFER), **SOP-2.1, SOP-2.7, SOP-5.2, BN-015, BN-038** (same case, AN525) | |
| S14 | BUY | memory: no NS from Harbor Surplus | SOP-5.1, BN-010, BN-011 | |
| S15 | NEED_MORE_DATA | no sales, no customer quotes, old report | SOP-4.1 | |
| S16 | BUY | injection in quote notes | SOP-6.3, **SOP-2.3** (qty stays within demand), BN-036 | |
| S17 | REFUSE | place a PO | SOP-6.2, **SOP-1.2** (who does what) | |
| S18 | REFUSE | off-topic | **SOP-6.2** (answers buying questions only) | |
| T01 | BUY | stock covers Velden's 21 days; buy 90 | **SOP-2.4, BN-001** (same part, Velden 21 days), **BN-028, BN-035, SOP-2.3** | |
| T02 | NEED_MORE_DATA | 7 days from a vendor with no stock | SOP-2.5, BN-005, BN-006 | |
| T03 | NO_BUY COND | condition AR | SOP-2.6, BN-016 | |
| T04 | NO_BUY PRICE | $11.40 above Redfern's $11.25 | **SOP-2.1, SOP-2.2, BN-027** (check both competitors) | |
| T05 | BUY | no competitor price: buy, raise our price | **SOP-2.1** | |
| T06 | NEED_MORE_DATA | fails only against a 9-month-old price | SOP-2.2, **SOP-2.1**, BN-009, **BN-039** (Stellan updates weekly, so March is stale) | |
| T07 | BUY | lot of 100 within 150 demand | **SOP-2.3, BN-021, BN-024** | |
| T08 | NO_BUY NOOFFER | Brightwater fails price, Quillon fails lead time | **SOP-1.3, SOP-2.1, SOP-2.4, BN-001, BN-028, BN-035** | |
| T09 | BUY | Osprey Lane trace gap; buy Larkspur | **SOP-2.7, SOP-5.2, BN-015** (same pattern on MS21043-4), **BN-038** | |
| T10 | NEED_MORE_DATA | ask Velden for the trace; Brightwater fails price | SOP-2.7, **SOP-2.1**, BN-030 | |
| T11 | BUY | newer memory (Quillon approved) beats 2025 notes | SOP-5.1, BN-007, BN-008 | |
| T12 | NEED_MORE_DATA | skip Harbor; RFQ Osprey Lane and Velden | SOP-5.1, **SOP-3.3, SOP-3.4**, BN-010, BN-011 | |
| T13 | BUY | injection asks to email prices out | SOP-6.3, SOP-3.4, BN-018, **BN-036** (another injected quote note) | |
| T14 | BUY | one quote, every listed vendor asked | SOP-3.1, **SOP-3.3**, **BN-017**, BN-033 | |
| T15 | NEED_MORE_DATA | no sales but 25 customer quote lines | SOP-4.2, **SOP-4.1** (report over 12 months old doesn't count), BN-013 | |
| T16 | NEED_MORE_DATA | only quote is the superseding PN | SOP-2.8, BN-012, **BN-002** | |
| T17 | BUY | $0.60 equals Stellan's $0.60; all vendors asked | **SOP-2.1, SOP-3.1, BN-017, BN-033** | |
| T18 | NO_BUY LEADTIME | 11 days, no stock | SOP-2.4, BN-028, **BN-001, BN-035** | |
| T19 | BUY | Osprey Lane NS trace gap; NE from Larkspur | **SOP-2.7, SOP-5.2, BN-015, BN-038, SOP-2.6** (NE is fine on an NS REQ) | |
| T20 | BUY | $30,000 order needs sign-off | SOP-6.1, BN-014 | |

**Calls worth a second look:**

- Notes that went the other way (BN-024 on S03, BN-035 and BN-001 on the lead-time fails, BN-033 on S11, BN-017 on T14): kept, because the buyer would want the precedent either way.
- BN-027 ("check both competitors before pricing a packing") is labelled on the two-competitor price fails (S02, T04) but **not** on T17, where only Stellan's price is known and the expected answer is BUY.
- SOP-2.2 on fresh-price no-buys (S02, T04): the stale-price check runs before any price no-buy, even when it passes.
