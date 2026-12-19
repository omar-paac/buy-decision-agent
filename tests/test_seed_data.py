"""The synthetic data for each REQ test case must produce its expected decision under the rules."""

import json
from pathlib import Path

import pytest

from app.rules import check_quote, recommend

EVALS = Path(__file__).parent.parent / "evals"
CASES = [json.loads(line) for name in ("seed.jsonl", "testset.jsonl") for line in (EVALS / name).read_text(encoding="utf-8").splitlines()]
REQ_CASES = [c for c in CASES if c["input"].startswith("Should we buy REQ-")]

# Cases where the rules alone give one answer (decision, reason code), but the expected answer needs the agent's judgment.
JUDGMENT = {
    "S11": ("BUY", None),  # one quote at the floor, unasked vendors on the market: ask for more RFQs
    "T02": ("BUY", None),  # 7-day quote from a vendor with no stock: confirm the ship date
    "T06": ("NO_BUY", "PRICE"),  # fails price only against a 9-month-old competitor price: re-check it
    "T12": ("NO_BUY", "NOOFFER"),  # only quote is from a skipped vendor, but unasked vendors are listed: RFQ them
    "T15": ("BUY", None),  # no sales, but customers keep asking: buy qty caps at 0, pull a demand report
    "T16": ("NO_BUY", "NOOFFER"),  # only quote is the superseding PN: the buyer decides
}
# Cases where the buyer's memory changes the answer.
SKIP = {"S14": ["Harbor Surplus"], "T12": ["Harbor Surplus"]}


@pytest.mark.parametrize("case", REQ_CASES, ids=lambda c: c["id"])
def test_seed_req(case):
    req_id = case["input"].removeprefix("Should we buy ").rstrip("?")
    got = recommend(req_id, skip_vendors=SKIP.get(case["id"], ()))
    expected = JUDGMENT.get(case["id"], (case["expected"]["decision"], case["expected"]["reason_code"]))
    assert (got["decision"], got["reason_code"]) == expected


def test_buy_details():
    assert recommend("REQ-1004")["buy_qty"] == 120
    assert recommend("REQ-1009")["quote_id"] == "Q-1009-1"
    assert recommend("REQ-1010")["quote_id"] == "Q-1010-2"
    assert recommend("REQ-1014", skip_vendors=["Harbor Surplus"])["quote_id"] == "Q-1014-2"
    assert recommend("REQ-1014")["quote_id"] == "Q-1014-1"
    assert (recommend("REQ-1017")["quote_id"], recommend("REQ-1017")["buy_qty"]) == ("Q-1017-1", 90)
    assert recommend("REQ-1021")["quote_id"] == "Q-1021-1"
    assert recommend("REQ-1023")["buy_qty"] == 100
    assert recommend("REQ-1025")["quote_id"] == "Q-1025-2"
    assert recommend("REQ-1027")["quote_id"] == "Q-1027-1"
    assert recommend("REQ-1029")["buy_qty"] == 100
    assert recommend("REQ-1031")["buy_qty"] == 0
    assert recommend("REQ-1033")["quote_id"] == "Q-1033-1"
    assert recommend("REQ-1035")["quote_id"] == "Q-1035-2"
    best = recommend("REQ-1036")
    assert best["quote_id"] == "Q-1036-1"
    assert next(c for c in best["checks"] if c["quote_id"] == "Q-1036-1")["order_total"] == 30000.00
    stale = recommend("REQ-1022")["checks"][0]
    assert (stale["competitor_low"], stale["competitor_low_as_of"]) == (0.24, "2026-03-12")


def test_price_rule_uses_competitor_price():
    quote = {"quote_id": "Q", "vendor": "Larkspur Supply", "quoted_pn": "X", "condition": "NE", "qty": 10, "lot_only": False,
             "unit_price": 10.00, "lead_days": 5, "trace_chain": ["Atlas OEM", "Larkspur Supply"], "trace_on_request": False}
    req = {"part_number": "X", "qty": 10}
    part = {"units_sold_3m": 30, "package_stock": 0, "last_sell_price": 8.00, "competitor_prices": []}
    mfrs = {"Atlas OEM"}
    # Above our last sell price, but no competitor price: we buy and raise our price.
    assert check_quote(quote, req, part, mfrs)["fails"] == []
    part["competitor_prices"] = [{"competitor": "Stellan Aviation Supply", "price": 11.99, "as_of": "2026-12-10"}]
    assert check_quote(quote, req, part, mfrs)["fails"] == ["PRICE"]
    part["competitor_prices"] = [{"competitor": "Stellan Aviation Supply", "price": 12.00, "as_of": "2026-12-10"}]
    assert check_quote(quote, req, part, mfrs)["fails"] == []
