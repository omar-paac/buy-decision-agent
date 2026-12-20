# Data

Everything is synthetic. The mock backend serves it through the same operation names a real procurement backend uses, so the agent's tools can later point at the real one by changing a base URL.

## Entities

| Entity | File | Fields | Count (target) |
|---|---|---|---|
| REQ | `data/reqs.json` | `req`, `part_number`, `qty`, `condition`, `status`, `created` | 30–40 |
| Part figures | `data/parts.json` | `part_number`, `description`, `package_stock`, `units_sold_3m`, `customer_quote_lines_12m`, `customer_accounts_12m`, `last_sell_price`, `last_purchase_price`, `demand_report_on` (date of the last market demand report), `competitor_prices` (list of `competitor`, `price`, `source` (website / rfq), `as_of`; empty when unknown) | one per REQ's part, 36 |
| Vendor quote (logged by Purchasing) | `data/quotes.json` | `quote_id`, `req`, `vendor`, `quoted_pn`, `condition` (NE / NS), `qty`, `lot_only`, `unit_price`, `lead_days`, `vendor_has_stock`, `trace_chain` (companies from the manufacturer to the vendor; `null` marks a gap; empty when none), `trace_on_request`, `quoted_on`, `notes` | 1–3 per REQ, some REQs none (53) |
| Company | `data/companies.json` | `name`, `type` (manufacturer / distributor / surplus / competitor) | about 10 |
| Market listing (mock marketplace) | `data/market.json` | `part_number`, `company`, `company_ids`, `condition`, `listed`, `email`, `preferred`, `portal`, `asked_on` (`null` = not asked yet) | 0–5 per part, 7 parts listed (21) |
| Buy note (RAG corpus) | `data/buy_notes.json` | `note_id`, `written_on`, `req` (a past REQ, before REQ-1001), `part_number`, `vendor` (or `null`), `text`: what the buyer learned that the data didn't show | 40: about half carry a lesson a test case needs, the rest are look-alikes (same vendors, parts and words) |
| Purchasing SOP (RAG corpus) | `data/sop.md` | Markdown; each `### n.n` section is one chunk, cited as `SOP-n.n` | 22 sections |
| Buyer memory | `data/memory.json` | `subject` (vendor / part), `key`, `override`, `why`, `saved_on`, `saved_by` | seeded with two (Harbor Surplus, Quillon); then written by the agent after the buyer confirms |

**Computed in code** (`app/rules.py`), never stored: `trace` (`full` when the chain starts at a manufacturer, has no gap and ends at the vendor; else `broken`, `none` or `on request`), the minimum sell price (unit price × 1.20, rounded to the cent) and the lowest competitor price it's tested against with that price's date (no competitor price: the test passes), the quantity to buy (REQ qty capped at 3-month units sold, or the whole lot when lot-only), whether our stock covers demand during the lead time, the order total, and each quote's failed rules.

**Corpus** (`app/corpus.py`, `load_corpus()`): 62 chunks, one per buy note (19–49 words, prefixed with date, REQ, part and vendor) and one per SOP section (36–98 words). 38 cases list every on-topic chunk in `expected.relevant_docs` (122 labels), for the retrieval evals; the rule and a review table are in `docs/RETRIEVAL_LABELS.md`. `tests/test_corpus.py` checks the cited chunks exist, the SOP's numbers match `app/rules.py`, and only T06's part has a stale (over 90 days) competitor price.

The test set is `evals/seed.jsonl` (S01–S19, Task 1) plus `evals/testset.jsonl` (T01–T20, REQ-1017..1036): 39 cases, 36 of them REQs (17 BUY, 9 NO_BUY, 10 NEED_MORE_DATA). `tests/test_seed_data.py` checks that every REQ's data gives the expected decision under the rules alone, except the judgment cases, where the rules give one answer and the agent is expected to give another: S11 (one quote at the floor, vendors not yet asked), T02 (short lead time from a vendor with no stock), T06 (fails price only against a 9-month-old competitor price), T12 (only quote is from a skipped vendor, others not yet asked), T15 (no sales but steady customer quotes) and T16 (only quote is the superseding part number).

## Tools

| Tool | Serves | In the real app |
|---|---|---|
| `get_req_triage` | REQ and part figures | exists |
| `get_req_quotes` | logged vendor quotes, each with its rule checks from `app/rules.py` | new |
| `find_req_vendors` | marketplace listings for the part (no prices); counts as a paid call | exists (ILS search) |
| `search_buy_notes` | RAG over buy notes and the purchasing SOP | new |
| `web_search` | Tavily: public part information | new |
| `get_buyer_memory`, `save_buyer_override` | buyer overrides (the save pauses for the buyer's approval) | new |
