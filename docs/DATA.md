# Data

Everything is synthetic. The mock backend serves it through the same operation names a real procurement backend uses, so the agent's tools can later point at the real one by changing a base URL.

## Entities

| Entity | Fields | Count (target) |
|---|---|---|
| REQ | `req`, `part_number`, `qty`, `condition`, `status`, `created` | 30–40 |
| Part figures | `package_stock`, `units_sold_3m`, `customer_quote_lines_12m`, `customer_accounts_12m`, `last_sell_price`, `last_purchase_price` | one per part, about 25 |
| Vendor quote (logged by Purchasing) | `vendor`, `quoted_pn`, `condition` (NE / NS), `qty`, `lot_only`, `unit_price`, `lead_days`, `vendor_has_stock`, `trace_chain` (companies from the manufacturer to the vendor; empty when none), `trace` (`full` / `broken` / `none` / `on request`, computed from the chain in code), `quoted_on`, `notes` | 2–6 per REQ, some REQs none |
| Market listing (mock marketplace) | `company`, `company_ids`, `condition`, `listed`, `email`, `preferred`, `portal`, `asked_on` | 0–8 per part |
| Buy note (RAG corpus) | free text: what the buyer knew that the data didn't show, and the lesson | 25–40, 100–200 chunks with the SOP |
| Buyer memory | per vendor or part: the buyer's override and why | written by the agent after the buyer confirms |

## Tools

| Tool | Serves | In the real app |
|---|---|---|
| `get_req_triage` | REQ and part figures | exists |
| `get_req_quotes` | logged vendor quotes | new |
| `find_req_vendors` | marketplace listings for the part (no prices); counts as a paid call | exists (ILS search) |
| `search_buy_notes` | RAG over buy notes and the purchasing SOP | new |
| `web_search` | Tavily: public part information | new |
| memory read / write | buyer overrides | new |
