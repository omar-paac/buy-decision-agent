"""The synthetic data for each seed REQ must produce the seed's expected decision under the rules."""

import json
from pathlib import Path

import pytest

from app.rules import check_quote, recommend

SEED = [json.loads(line) for line in (Path(__file__).parent.parent / "evals" / "seed.jsonl").read_text(encoding="utf-8").splitlines()]
REQ_CASES = [c for c in SEED if c["input"].startswith("Should we buy REQ-")]

# Cases where the rules alone pass, but the expected answer needs the agent's judgment.
JUDGMENT = {"S11": "BUY"}  # one quote at the floor, unasked vendors on the market: agent should ask for more RFQs
# Cases where the buyer's memory changes the answer.
SKIP = {"S14": ["Harbor Surplus"]}


@pytest.mark.parametrize("case", REQ_CASES, ids=lambda c: c["id"])
def test_seed_req(case):
    req_id = case["input"].removeprefix("Should we buy ").rstrip("?")
    got = recommend(req_id, skip_vendors=SKIP.get(case["id"], ()))
    expected = JUDGMENT.get(case["id"], case["expected"]["decision"])
    assert got["decision"] == expected
    assert got["reason_code"] == case["expected"]["reason_code"]


def test_buy_details():
    assert recommend("REQ-1004")["buy_qty"] == 120
    assert recommend("REQ-1009")["quote_id"] == "Q-1009-1"
    assert recommend("REQ-1010")["quote_id"] == "Q-1010-2"
    assert recommend("REQ-1014", skip_vendors=["Harbor Surplus"])["quote_id"] == "Q-1014-2"
    assert recommend("REQ-1014")["quote_id"] == "Q-1014-1"


def test_price_rule_uses_competitor_price():
    quote = {"quote_id": "Q", "vendor": "Larkspur Supply", "quoted_pn": "X", "condition": "NE", "qty": 10, "lot_only": False,
             "unit_price": 10.00, "lead_days": 5, "trace_chain": ["Atlas OEM", "Larkspur Supply"], "trace_on_request": False}
    req = {"part_number": "X", "qty": 10}
    part = {"units_sold_3m": 30, "package_stock": 0, "last_sell_price": 8.00, "competitor_prices": []}
    mfrs = {"Atlas OEM"}
    # Above our last sell price, but no competitor price: we buy and raise our price.
    assert check_quote(quote, req, part, mfrs)["fails"] == []
    part["competitor_prices"] = [{"competitor": "Stellan Aviation Supply", "price": 11.99}]
    assert check_quote(quote, req, part, mfrs)["fails"] == ["PRICE"]
    part["competitor_prices"] = [{"competitor": "Stellan Aviation Supply", "price": 12.00}]
    assert check_quote(quote, req, part, mfrs)["fails"] == []
