"""The buy notes and SOP must agree with the rules code and cover every document the test cases cite."""

import json
from datetime import date
from pathlib import Path

from app.corpus import load_corpus
from app.rules import MARKUP, MAX_LEAD_DAYS, load

EVALS = Path(__file__).parent.parent / "evals"
CASES = [json.loads(line) for name in ("seed.jsonl", "testset.jsonl") for line in (EVALS / name).read_text(encoding="utf-8").splitlines()]
TODAY = date(2026, 12, 18)


def test_corpus_shape():
    corpus = load_corpus()
    ids = [c["id"] for c in corpus]
    assert len(ids) == len(set(ids))
    assert sum(c["source"] == "sop" for c in corpus) == 22
    assert sum(c["source"] == "buy_note" for c in corpus) == 40


def test_cited_docs_exist():
    ids = {c["id"] for c in load_corpus()}
    cited = {d for c in CASES for d in c["expected"].get("relevant_docs", [])}
    assert cited <= ids, cited - ids


def test_sop_matches_rules():
    sop = {c["id"]: c["text"] for c in load_corpus() if c["source"] == "sop"}
    assert f"x {MARKUP:.2f}" in sop["SOP-2.1"]
    assert f"{MAX_LEAD_DAYS} days or less" in sop["SOP-2.4"]


def test_notes_are_history():
    companies = {c["name"] for c in load("companies")}
    for n in load("buy_notes"):
        assert date.fromisoformat(n["written_on"]) <= TODAY
        assert n["req"] < "REQ-1001"
        assert n["vendor"] is None or n["vendor"] in companies


def test_only_intended_competitor_price_is_stale():
    """SOP-2.2: older than 90 days is stale. Only T06's part should have a stale price."""
    stale = {p["part_number"] for p in load("parts") for c in p["competitor_prices"]
             if (TODAY - date.fromisoformat(c["as_of"])).days > 90}
    assert stale == {"MS35338-44"}
