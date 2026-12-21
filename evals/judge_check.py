"""Judge validation: a person hand-labels answers; we report how often the LLM judge agrees.

    uv run python -m evals.judge_check sheet evals/results/baseline.jsonl   # writes evals/judge_labels.md to fill in
    uv run python -m evals.judge_check agree evals/results/baseline.jsonl   # compares the labels with the judge

The person marks each answer pass or fail on the judge's own rubric: right decision (and reason code), the expected
points covered, nothing that contradicts them. The judge's verdicts are not on the sheet, so they can't sway the label.
"""

import json
import re
import sys
from pathlib import Path

from evals.judge import actual_output, expected_output
from evals.run import load_cases

SHEET = Path(__file__).parent / "judge_labels.md"
LABEL = re.compile(r"\| ([ST]\d\d) \|.*\| *(pass|fail) *\|$", re.I)


def read_labels():
    """The labels already on the sheet, by case id: 'pass' or 'fail'."""
    rows = SHEET.read_text(encoding="utf-8").splitlines() if SHEET.exists() else []
    return {m.group(1): m.group(2).lower() for m in map(LABEL.match, map(str.strip, rows)) if m}


def sheet(path, ids):
    """Write the sheet; labels already filled in are kept, so it can be rewritten mid-labelling."""
    cases = {c["id"]: c for c in load_cases()}
    records = {r["id"]: r for r in map(json.loads, Path(path).read_text(encoding="utf-8").splitlines())}
    kept = read_labels()
    lines = ["# Judge validation: hand labels", "",
             f"Answers from `{Path(path).name}`. For each case write **pass** or **fail** in the last column:",
             "pass = right decision (and reason code for a No buy), the expected points covered in substance, nothing that contradicts them.",
             "Facts is the case's data (the REQ, its quotes, the market, the buyer's memory), as the test set describes it.",
             "", "| Case | Question | Facts | Expected | Agent's answer | pass / fail |", "|---|---|---|---|---|---|"]
    for cid in ids:
        cell = lambda s: s.replace("|", "/").replace("\n", "<br>")  # noqa: E731
        lines.append(f"| {cid} | {cell(cases[cid]['input'])} | {cell(cases[cid]['scenario'])} | {cell(expected_output(cases[cid]))} | "
                     f"{cell(actual_output(records[cid]['answer']))} | {kept.get(cid, '')} |")
    SHEET.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {SHEET} ({len(ids)} cases, {len(kept)} labels kept)")


def agree(path):
    labels = {c: v == "pass" for c, v in read_labels().items()}
    judged = {r["id"]: r["correctness"]["score"] >= 0.5 for r in map(json.loads, Path(path).with_suffix(".judge.jsonl").read_text(encoding="utf-8").splitlines())}
    both = [(labels[c], judged[c]) for c in labels]
    tp = sum(h and j for h, j in both)
    tn = sum(not h and not j for h, j in both)
    n = len(both)
    observed = (tp + tn) / n
    p_yes = (sum(h for h, _ in both) / n) * (sum(j for _, j in both) / n)
    p_no = (sum(not h for h, _ in both) / n) * (sum(not j for _, j in both) / n)
    kappa = (observed - p_yes - p_no) / (1 - p_yes - p_no) if p_yes + p_no < 1 else float("nan")
    print(f"labelled {n}; agreement {observed:.2f}; Cohen's kappa {kappa:.2f}")
    print(f"both pass {tp}, both fail {tn}, judge pass / human fail {sum(j and not h for h, j in both)}, "
          f"judge fail / human pass {sum(h and not j for h, j in both)}")
    for c in labels:
        if labels[c] != judged[c]:
            print(f"  disagree {c}: human {'pass' if labels[c] else 'fail'}, judge {'pass' if judged[c] else 'fail'}")


if __name__ == "__main__":
    command, path = sys.argv[1], sys.argv[2]
    if command == "sheet":
        sheet(path, sys.argv[3].split(","))
    else:
        agree(path)
