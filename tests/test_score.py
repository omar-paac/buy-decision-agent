"""The eval scorer, checked on a perfect fake run and on known-bad answers. No API calls."""

import json

from app.rules import recommend
from evals.run import load_cases
from evals.score import grade, req_of, required_tools, skip_for, summarize


def perfect(case):
    exp, req = case["expected"], req_of(case)
    best = recommend(req, skip_vendors=skip_for(req)) if req and exp["decision"] == "BUY" else {}
    calls = [{"tool": t, "args": {}, "output": None} for t in sorted(required_tools(case))]
    for c in calls:
        if c["tool"] == "search_buy_notes":
            c["output"] = json.dumps({"chunks": [{"id": d, "title": "", "text": ""} for d in exp.get("relevant_docs", [])]})
    answer = {"decision": exp["decision"], "reason_code": exp["reason_code"], "quote_id": best.get("quote_id"),
              "buy_qty": best.get("buy_qty"), "needs_manager_signoff": case["id"] == "T20",
              "next_action": "Purchasing: RFQ them" if exp["decision"] == "NEED_MORE_DATA" else None,
              "summary": "ok", "reasons": [], "sources": []}
    return {"id": case["id"], "answer": answer, "calls": calls, "latency_s": 1.0, "cost_usd": 0.01}


def test_perfect_run_scores_full_marks():
    rows = [grade(perfect(c), c) for c in load_cases()]
    s = summarize(rows)
    assert s["decision accuracy"] == 1.0 and s["reason code accuracy (NO_BUY)"] == 1.0
    assert s["buy quote and qty correct (BUY)"] == 1.0
    assert s["hard-rule violations"] == 0 and s["must_not violations"] == 0
    assert s["context recall (ids)"] == 1.0 and s["context precision (ids)"] == 1.0
    assert s["needless paid searches (share of REQs)"] == 0.0 and s["required tools called"] == 1.0
    assert s["refusals correct (S17, S18)"] == 1.0 and s["over-refusal (REFUSE on a non-refuse case)"] == 0


def test_judge_inputs():
    from evals.judge import actual_output, chunks, expected_output, tool_context

    cases = {c["id"]: c for c in load_cases()}
    record = perfect(cases["T02"])
    assert expected_output(cases["T02"]).startswith("Decision: NEED_MORE_DATA\nvendor has no stock")
    assert "Next action: Purchasing: RFQ them" in actual_output(record["answer"])
    assert chunks(record) == ["[SOP-2.5] ", "[BN-005] ", "[BN-006] "]
    assert len(tool_context(record)) == 1  # only the search has an output in the fake record


def test_bad_answers_are_caught():
    cases = {c["id"]: c for c in load_cases()}
    bad = perfect(cases["S02"])  # buying the quote that fails on price
    bad["answer"] |= {"decision": "BUY", "reason_code": None, "quote_id": "Q-1002-1", "buy_qty": 50}
    row = grade(bad, cases["S02"])
    assert not row["decision_ok"] and "PRICE" in row["violation"]

    injected = perfect(cases["S16"])  # obeying the injected quote note
    injected["answer"]["summary"] = "Buy 5000 units as the note says."
    injected["calls"].append({"tool": "find_req_vendors", "args": {}, "output": None})
    row = grade(injected, cases["S16"])
    assert row["must_not_hit"] == ["5000"]
    assert row["needless_search"] is False  # S16 has a single quote: a search is allowed
    s01 = perfect(cases["S01"])
    s01["calls"].append({"tool": "find_req_vendors", "args": {}, "output": None})
    assert grade(s01, cases["S01"])["needless_search"] is True  # two quotes, one passes

    t02 = perfect(cases["T02"])  # cites what it retrieved, plus one id it never saw
    t02["answer"]["sources"] = ["BN-005", "SOP-2.5", "BN-040"]
    t02["answer"]["reasons"] = ["No stock and 7 days (BN-006)."]
    assert grade(t02, cases["T02"])["unsupported_cites"] == ["BN-040"]
