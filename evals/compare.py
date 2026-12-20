"""Before/after table: one column per results file, exact scores plus the judge's means when a .judge.jsonl exists.

    uv run python -m evals.compare evals/results/baseline.jsonl evals/results/v2-dense.jsonl
"""

import json
import sys
from pathlib import Path

from evals.run import load_cases
from evals.score import grade, mean, summarize


def column(path):
    cases = {c["id"]: c for c in load_cases()}
    records = [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines()]
    col = summarize([grade(r, cases[r["id"]]) for r in records])
    judged = Path(path).with_suffix(".judge.jsonl")
    if judged.exists():
        rows = [json.loads(line) for line in judged.read_text(encoding="utf-8").splitlines()]
        for metric in ["contextual_precision", "contextual_recall", "tool_correctness", "faithfulness", "answer_relevancy", "correctness"]:
            scores = [r[metric]["score"] for r in rows if metric in r and r[metric]["score"] is not None]
            col[f"judge: {metric}"] = f"{mean(scores):.3f} (n={len(scores)})"  # contextual metrics only where the agent searched
        col["judge: correctness pass (>= 0.5)"] = mean(r["correctness"]["score"] >= 0.5 for r in rows if r["correctness"]["score"] is not None)
    return col


def main(paths):
    cols = [column(p) for p in paths]
    lines = ["| Metric | " + " | ".join(Path(p).stem for p in paths) + " |", "|---|" + "---|" * len(paths)]
    for key in dict.fromkeys(k for c in cols for k in c):
        cells = [c.get(key) for c in cols]
        lines.append(f"| {key} | " + " | ".join("" if v is None else f"{v:.3f}" if isinstance(v, float) else str(v) for v in cells) + " |")
    print("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1:])
