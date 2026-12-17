"""The synthetic data for each seed REQ must produce the seed's expected decision under the rules."""

import json
from pathlib import Path

import pytest

from app.rules import recommend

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
