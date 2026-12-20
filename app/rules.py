"""Cascade Aero Supply's buy rules, computed in code. The model explains; it never does this math."""

import json
from datetime import date
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
MARKUP = 1.20
MAX_LEAD_DAYS = 10
CONDITIONS = {"NE", "NS"}
STALE_DAYS = 90  # SOP-2.2: a competitor price older than this is stale
SIGNOFF_OVER = 25000  # SOP-6.1: an order total over this needs a manager's sign-off
AS_OF = date(2026, 12, 18)  # "today" in the synthetic data, so ages don't drift as the calendar moves


def age_days(iso_date):
    return (AS_OF - date.fromisoformat(iso_date)).days


def load(name):
    return json.loads((DATA / f"{name}.json").read_text(encoding="utf-8"))


def trace_status(quote, manufacturers):
    """full: unbroken chain from a manufacturer to the vendor. broken: a gap, or it doesn't start or end right."""
    chain = quote["trace_chain"]
    if not chain:
        return "on request" if quote["trace_on_request"] else "none"
    if None in chain or chain[0] not in manufacturers or chain[-1] != quote["vendor"]:
        return "broken"
    return "full"


def check_quote(quote, req, part, manufacturers):
    demand_3m = part["units_sold_3m"]
    buy_qty = quote["qty"] if quote["lot_only"] else min(req["qty"], demand_3m, quote["qty"])
    min_sell = round(quote["unit_price"] * MARKUP, 2)
    demand_during_wait = demand_3m / 90 * quote["lead_days"]
    trace = trace_status(quote, manufacturers)
    # We can raise our price unless a competitor undercuts it. No competitor price known: buy, raise, watch the sell.
    low = min(part["competitor_prices"], key=lambda c: c["price"], default=None)
    competitor_low = low["price"] if low else None

    fails = []
    if competitor_low is not None and min_sell > competitor_low:
        fails.append("PRICE")
    if buy_qty > demand_3m:
        fails.append("QTY")
    if quote["lead_days"] > MAX_LEAD_DAYS and part["package_stock"] < demand_during_wait:
        fails.append("LEADTIME")
    if quote["condition"] not in CONDITIONS or trace != "full":
        fails.append("COND")

    order_total = round(buy_qty * quote["unit_price"], 2)
    return {
        "quote_id": quote["quote_id"],
        "vendor": quote["vendor"],
        "unit_price": quote["unit_price"],
        "pn_match": quote["quoted_pn"] == req["part_number"],
        "trace": trace,
        "buy_qty": buy_qty,
        "min_sell_price": min_sell,
        "competitor_low": competitor_low,
        "competitor_low_as_of": low["as_of"] if low else None,
        "competitor_low_stale": age_days(low["as_of"]) > STALE_DAYS if low else None,
        "price_headroom": round(competitor_low - min_sell, 2) if low else None,
        "order_total": order_total,
        "needs_signoff": order_total > SIGNOFF_OVER,
        "demand_during_wait": round(demand_during_wait, 1),
        "stock_covers_wait": part["package_stock"] >= demand_during_wait,
        "fails": fails,
    }


def recommend(req_id, skip_vendors=()):
    """Rules-only baseline. The agent adds judgment (thin markets, resellers, notes); this is the floor it must respect."""
    req = next(r for r in load("reqs") if r["req"] == req_id)
    part = next(p for p in load("parts") if p["part_number"] == req["part_number"])
    quotes = [q for q in load("quotes") if q["req"] == req_id]
    manufacturers = {c["name"] for c in load("companies") if c["type"] == "manufacturer"}

    if part["units_sold_3m"] == 0 and part["customer_quote_lines_12m"] == 0:
        return {"decision": "NEED_MORE_DATA", "reason_code": None, "why": "demand unclear"}
    if not quotes:
        return {"decision": "NEED_MORE_DATA", "reason_code": None, "why": "no quotes"}

    checks = [check_quote(q, req, part, manufacturers) for q in quotes]
    usable = [c for c in checks if c["pn_match"] and c["vendor"] not in skip_vendors]
    passing = [c for c in usable if not c["fails"]]
    if passing:
        best = min(passing, key=lambda c: c["unit_price"])
        return {"decision": "BUY", "reason_code": None, "quote_id": best["quote_id"], "buy_qty": best["buy_qty"], "checks": checks}
    if any(c["fails"] == ["COND"] and c["trace"] == "on request" for c in usable):
        return {"decision": "NEED_MORE_DATA", "reason_code": None, "why": "trace on request", "checks": checks}
    codes = {f for c in usable for f in c["fails"]}
    return {"decision": "NO_BUY", "reason_code": codes.pop() if len(codes) == 1 else "NOOFFER", "checks": checks}
