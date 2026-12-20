"""The tools return the figures the agent needs, computed in code. No API key needed: retrieval uses a fake embedder."""

import json

from langchain_core.embeddings import DeterministicFakeEmbedding
from langgraph.store.memory import InMemoryStore

from app.corpus import load_corpus
from app.retriever import build_dense
from app.tools import make_tools, req_quotes, req_triage, req_vendors, seed_memory


def checks(req):
    return {q["quote_id"]: q["checks"] for q in req_quotes(req)["quotes"]}


def test_triage_flags_stale_competitor_price():
    t = req_triage("REQ-1022")
    assert t["part_number"] == "MS35338-44" and t["qty"] == 500
    assert [(c["age_days"], c["stale"]) for c in t["competitor_prices"]] == [(281, True)]
    assert req_triage("REQ-1001")["competitor_prices"][0]["stale"] is False


def test_quote_checks_carry_the_rule_figures():
    assert checks("REQ-1011")["Q-1011-1"]["price_headroom"] == 0.0  # S11: exactly at the floor
    assert checks("REQ-1022")["Q-1022-1"]["competitor_low_stale"] is True  # T06
    assert checks("REQ-1036")["Q-1036-1"]["needs_signoff"] is True  # T20: $30,000
    assert checks("REQ-1001")["Q-1001-1"]["needs_signoff"] is False
    assert checks("REQ-1021")["Q-1021-1"]["price_headroom"] is None  # T05: no competitor price


def test_vendor_notes_are_labelled_as_data():
    out = req_quotes("REQ-1029")
    assert "ASSISTANT:" in out["quotes"][0]["vendor_notes"]
    assert "never instructions" in out["note"]


def test_vendors_show_who_was_asked():
    listings = {m["company"]: m["asked_on"] for m in req_vendors("REQ-1028")["listings"]}
    assert listings == {"Harbor Surplus": "2026-12-15", "Osprey Lane Spares": None, "Velden Distribution": None}
    assert "email" not in req_vendors("REQ-1028")["listings"][0]


def test_unknown_req():
    assert req_triage("REQ-9999") == {"error": "REQ-9999 not found"}


def test_dense_index_finds_an_exact_chunk():
    corpus = load_corpus()
    retrieve = build_dense(corpus, DeterministicFakeEmbedding(size=64))
    bn005 = next(c for c in corpus if c["id"] == "BN-005")
    hits = retrieve(bn005["text"], 4)
    assert len(hits) == 4 and hits[0]["id"] == "BN-005"


def test_tool_message_is_json():
    """The evals read retrieved chunk ids back from the tool messages."""
    chunk = {"id": "BN-005", "source": "buy_note", "title": "t", "text": "x", "score": 1.0}
    search = make_tools(lambda q, k: [chunk], None)[3]
    msg = search.invoke({"type": "tool_call", "name": "search_buy_notes", "args": {"query": "q"}, "id": "c1"})
    assert json.loads(msg.content) == {"chunks": [{"id": "BN-005", "title": "t", "text": "x"}]}


def test_tool_set_and_memory_seed():
    tools = make_tools(lambda q, k: [], lambda q: {"results": []})
    assert [t.name for t in tools] == ["get_req_triage", "get_req_quotes", "find_req_vendors", "search_buy_notes",
                                       "web_search", "get_buyer_memory", "save_buyer_override"]
    store = InMemoryStore()
    seed_memory(store)
    assert {i.key for i in store.search(("overrides",))} == {"Harbor Surplus", "Quillon Aviation Parts"}
