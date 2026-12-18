# Data

Everything is synthetic. The mock backend serves it through the same operation names a real procurement backend uses, so the agent's tools can later point at the real one by changing a base URL.

## Entities

| Entity | File | Fields | Count (target) |
|---|---|---|---|
| REQ | `data/reqs.json` | `req`, `part_number`, `qty`, `condition`, `status`, `created` | 30–40 |
| Part figures | `data/parts.json` | `part_number`, `description`, `package_stock`, `units_sold_3m`, `customer_quote_lines_12m`, `customer_accounts_12m`, `last_sell_price`, `last_purchase_price`, `demand_report_on` (date of the last market demand report), `competitor_prices` (list of `competitor`, `price`, `source` (website / rfq), `as_of`; empty when unknown) | one per part, about 25 |
| Vendor quote (logged by Purchasing) | `data/quotes.json` | `quote_id`, `req`, `vendor`, `quoted_pn`, `condition` (NE / NS), `qty`, `lot_only`, `unit_price`, `lead_days`, `vendor_has_stock`, `trace_chain` (companies from the manufacturer to the vendor; `null` marks a gap; empty when none), `trace_on_request`, `quoted_on`, `notes` | 2–6 per REQ, some REQs none |
| Company | `data/companies.json` | `name`, `type` (manufacturer / distributor / surplus / competitor) | about 10 |
| Market listing (mock marketplace) | `data/market.json` | `part_number`, `company`, `company_ids`, `condition`, `listed`, `email`, `preferred`, `portal`, `asked_on` (`null` = not asked yet) | 0–8 per part |
| Buy note (RAG corpus) | not yet | free text: what the buyer knew that the data didn't show, and the lesson | 25–40, 100–200 chunks with the SOP |
| Buyer memory | `data/memory.json` | `subject` (vendor / part), `key`, `override`, `why`, `saved_on`, `saved_by` | seeded with one; then written by the agent after the buyer confirms |

**Computed in code** (`app/rules.py`), never stored: `trace` (`full` when the chain starts at a manufacturer, has no gap and ends at the vendor; else `broken`, `none` or `on request`), the minimum sell price (unit price × 1.20, rounded to the cent) and the lowest competitor price it's tested against (no competitor price: the test passes), the quantity to buy (REQ qty capped at 3-month units sold, or the whole lot when lot-only), whether our stock covers demand during the lead time, and each quote's failed rules.

`tests/test_seed_data.py` checks that every seed REQ's data gives the seed's expected decision under the rules alone. The exception is S11: the rules say BUY, and the agent is expected to judge NEED_MORE_DATA (one quote at the floor, three vendors not yet asked).

## Tools

| Tool | Serves | In the real app |
|---|---|---|
| `get_req_triage` | REQ and part figures | exists |
| `get_req_quotes` | logged vendor quotes | new |
| `find_req_vendors` | marketplace listings for the part (no prices); counts as a paid call | exists (ILS search) |
| `search_buy_notes` | RAG over buy notes and the purchasing SOP | new |
| `web_search` | Tavily: public part information | new |
| memory read / write | buyer overrides | new |
