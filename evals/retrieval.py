"""Replay the agent's own search_buy_notes queries from a results file against each retriever, scored on the labels.

    uv run python -m evals.retrieval evals/results/baseline.jsonl

Same queries for every retriever, so the comparison is the retriever alone, not the agent's choice of words.
Per case: recall = labelled chunks found in the top 4 of any of its queries; precision = share of the distinct chunks
returned that are labelled; MRR = 1 / rank of the first labelled chunk, averaged over queries.
"""

import json
import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

from app.retriever import build_bm25, build_dense, build_hybrid  # noqa: E402
from evals.run import load_cases  # noqa: E402
from evals.score import mean, req_of  # noqa: E402

K = 4


def queries(path):
    out = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        out[r["id"]] = [c["args"]["query"] for c in r["calls"] if c["tool"] == "search_buy_notes"]
    return out


def score(retrieve, labelled, by_case):
    rows = []
    for cid, rel in labelled.items():
        qs = by_case.get(cid, [])
        ranked = [[h["id"] for h in retrieve(q, K)] for q in qs]
        got = {i for r in ranked for i in r}
        rr = [next((1 / n for n, i in enumerate(r, 1) if i in rel), 0.0) for r in ranked]
        rows.append({"id": cid, "recall": len(rel & got) / len(rel), "precision": len(rel & got) / len(got) if got else 0.0,
                     "mrr": mean(rr) if rr else 0.0, "queries": len(qs)})
    return rows


def main(path):
    labelled = {c["id"]: set(c["expected"]["relevant_docs"]) for c in load_cases() if req_of(c) and c["expected"].get("relevant_docs")}
    by_case = queries(path)
    dense, bm25 = build_dense(), build_bm25()
    retrievers = {"dense": dense, "bm25": bm25, "hybrid": build_hybrid(dense, bm25)}
    results = {name: score(r, labelled, by_case) for name, r in retrievers.items()}
    lines = [f"# Retrieval replay: `{Path(path).name}` ({sum(len(by_case.get(c, [])) for c in labelled)} queries, "
             f"{len(labelled)} labelled cases, top {K})", "", "| Retriever | Recall | Precision | MRR |", "|---|---|---|---|"]
    for name, rows in results.items():
        lines.append(f"| {name} | {mean(r['recall'] for r in rows):.3f} | {mean(r['precision'] for r in rows):.3f} | {mean(r['mrr'] for r in rows):.3f} |")
    lines += ["", "| Case | " + " | ".join(f"{n} recall" for n in results) + " |", "|---|" + "---|" * len(results)]
    for i, cid in enumerate(labelled):
        lines.append(f"| {cid} | " + " | ".join(f"{results[n][i]['recall']:.2f}" for n in results) + " |")
    out = Path(path).with_suffix(".retrieval.md")
    out.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1])
