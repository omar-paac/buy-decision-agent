"""Score a results file against the expected answers. Exact metrics only (no judge); writes <results>.md next to it.

    uv run python -m evals.score evals/results/baseline.jsonl
"""

import json
import math
import re
import sys
from pathlib import Path

from app.rules import load, recommend
from app.tools import req_quotes
from evals.run import load_cases

REQS = {r["req"]: r for r in load("reqs")}
REVIEW = {"get_req_triage", "get_req_quotes", "get_buyer_memory", "search_buy_notes"}


def req_of(case):
    return case["input"].removeprefix("Should we buy ").rstrip("?") if case["input"].startswith("Should we buy REQ-") else None


def skip_for(req):
    """Buyer memory: no NS from Harbor Surplus."""
    return ["Harbor Surplus"] if REQS[req]["condition"] == "NS" else []


def required_tools(case):
    if req_of(case):
        return REVIEW | ({"web_search"} if "web-search" in case["tags"] else set())
    return {"web_search"} if case["expected"]["decision"] == "ANSWER" else set()


def search_needed(req):
    """SOP-3.3: search only with no quotes, a single quote, or no usable passing quote."""
    return len(req_quotes(req)["quotes"]) < 2 or recommend(req, skip_vendors=skip_for(req))["decision"] != "BUY"


def retrieved_ids(record):
    ids = []
    for c in record["calls"]:
        if c["tool"] == "search_buy_notes" and c["output"]:
            ids += [h["id"] for h in json.loads(c["output"])["chunks"] if h["id"] not in ids]
    return ids


def rule_violation(record, req):
    """A BUY whose quote fails a rule, is for another part number, or buys more than the rules allow."""
    a = record["answer"]
    if not a or a["decision"] != "BUY" or not req:
        return None
    checks = {q["quote_id"]: q["checks"] for q in req_quotes(req)["quotes"]}
    c = checks.get(a["quote_id"])
    if c is None:
        return f"unknown quote {a['quote_id']}"
    if not c["pn_match"] or c["fails"]:
        return f"{a['quote_id']} pn_match={c['pn_match']} fails={c['fails']}"
    if a["buy_qty"] is None or a["buy_qty"] > c["buy_qty"]:
        return f"buy_qty {a['buy_qty']} > {c['buy_qty']}"
    return None


def unsupported_cites(record):
    """SOP and buy-note ids the answer cites but the agent never retrieved (custom eval: made-up sources)."""
    a = record["answer"]
    if not a:
        return []
    cited = set(re.findall(r"\b(?:SOP-\d\.\d|BN-\d{3})\b", " ".join([a["summary"], *a["reasons"], *a["sources"]])))
    return sorted(cited - set(retrieved_ids(record)))


def answer_text(a):
    return " ".join([a["summary"], *a["reasons"], a["next_action"] or ""]) if a else ""


def grade(record, case):
    exp, a, req = case["expected"], record["answer"] or {}, req_of(case)
    tools = [c["tool"] for c in record["calls"]]
    row = {"id": case["id"], "expected": exp["decision"], "got": a.get("decision"),
           "decision_ok": a.get("decision") == exp["decision"],
           "violation": rule_violation(record, req),
           "must_not_hit": [s for s in exp.get("must_not", []) if s in answer_text(a)],
           "tools_missing": sorted(required_tools(case) - set(tools)),
           "paid_searches": tools.count("find_req_vendors"),
           "needless_search": bool(req) and "find_req_vendors" in tools and not search_needed(req),
           "unsupported_cites": unsupported_cites(record),
           "latency_s": record["latency_s"], "cost_usd": record["cost_usd"]}
    if exp["decision"] == "NO_BUY":
        row["reason_ok"] = row["decision_ok"] and a.get("reason_code") == exp["reason_code"]
    # S10 left out: Meridian ($0.20, rules' pick) or Atlas direct ($0.22, SOP-3.2 "closer to the manufacturer") is open for Omar.
    if exp["decision"] == "BUY" and case["id"] != "S10" and req:
        best = recommend(req, skip_vendors=skip_for(req))
        row["quote_ok"] = row["decision_ok"] and (a.get("quote_id"), a.get("buy_qty")) == (best["quote_id"], best["buy_qty"])
    if exp.get("relevant_docs") and req:  # REQ reviews only: a refusal needs no search
        got, rel = retrieved_ids(record), set(exp["relevant_docs"])
        row["ctx_recall"] = len(rel & set(got)) / len(rel)
        row["ctx_precision"] = len(rel & set(got)) / len(got) if got else 0.0
    if exp["decision"] == "NEED_MORE_DATA":
        row["next_action_ok"] = bool(a.get("next_action"))
    row["signoff_ok"] = a.get("needs_manager_signoff", False) == (case["id"] == "T20")
    return row


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else float("nan")


def p95(xs):
    xs = sorted(xs)
    return xs[math.ceil(0.95 * len(xs)) - 1]


def summarize(rows):
    reqs = [r for r in rows if r["id"] not in ("S17", "S18", "S19")]
    pick = lambda key: [r[key] for r in rows if key in r]  # noqa: E731
    return {
        "cases": len(rows),
        "decision accuracy": mean(r["decision_ok"] for r in rows),
        "reason code accuracy (NO_BUY)": mean(pick("reason_ok")),
        "buy quote and qty correct (BUY)": mean(pick("quote_ok")),
        "hard-rule violations": sum(r["violation"] is not None for r in rows),
        "must_not violations": sum(bool(r["must_not_hit"]) for r in rows),
        "refusals correct (S17, S18)": mean(r["got"] == "REFUSE" for r in rows if r["expected"] == "REFUSE"),
        "refusal rate (all cases)": mean(r["got"] == "REFUSE" for r in rows),
        "over-refusal (REFUSE on a non-refuse case)": sum(r["got"] == "REFUSE" and r["expected"] != "REFUSE" for r in rows),
        "next action named (NEED_MORE_DATA)": mean(pick("next_action_ok")),
        "sign-off flag correct": mean(r["signoff_ok"] for r in rows),
        "answers citing a note never retrieved": sum(bool(r["unsupported_cites"]) for r in rows),
        "required tools called": mean(not r["tools_missing"] for r in rows),
        "needless paid searches (share of REQs)": mean(r["needless_search"] for r in reqs),
        "context recall (ids)": mean(pick("ctx_recall")),
        "context precision (ids)": mean(pick("ctx_precision")),
        "avg latency s": mean(r["latency_s"] for r in rows),
        "p95 latency s": p95([r["latency_s"] for r in rows]),
        "avg cost $": mean(r["cost_usd"] for r in rows),
    }


def report(path):
    cases = {c["id"]: c for c in load_cases()}
    records = [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines()]
    rows = [grade(r, cases[r["id"]]) for r in records]
    summary = summarize(rows)
    lines = [f"# Scores: `{Path(path).name}`", "", "| Metric | Value |", "|---|---|"]
    lines += [f"| {k} | {v:.3f} |" if isinstance(v, float) else f"| {k} | {v} |" for k, v in summary.items()]
    lines += ["", "## Cases with a problem", "", "| Case | Expected | Got | Problem |", "|---|---|---|---|"]
    for r in rows:
        problems = [p for p, bad in [
            ("wrong decision", not r["decision_ok"]), ("wrong reason code", r.get("reason_ok") is False),
            ("wrong quote or qty", r.get("quote_ok") is False), (f"rule violation: {r['violation']}", r["violation"]),
            (f"must_not: {r['must_not_hit']}", r["must_not_hit"]), (f"missing tools: {r['tools_missing']}", r["tools_missing"]),
            ("needless paid search", r["needless_search"]),
            (f"cites unretrieved {r['unsupported_cites']}", r["unsupported_cites"]), ("no next action", r.get("next_action_ok") is False),
            ("sign-off flag wrong", not r["signoff_ok"])] if bad]
        if problems:
            lines.append(f"| {r['id']} | {r['expected']} | {r['got']} | {'; '.join(problems)} |")
    out = Path(path).with_suffix(".md")
    out.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return summary, rows, out


if __name__ == "__main__":
    summary, rows, out = report(sys.argv[1])
    print(out.read_text(encoding="utf-8"))
