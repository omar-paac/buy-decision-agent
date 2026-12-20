"""Judged metrics (DeepEval, judge = gpt-5.4-mini) on a results file. Writes <results>.judge.jsonl and <results>.judge.md.

    uv run python -m evals.judge evals/results/baseline.jsonl

Retrieval: contextual precision and recall (the judge reads the scenario, since "Should we buy REQ-1018?" alone says nothing).
Agent: tool correctness (expected tools per case, as in evals/score.py).
End to end: faithfulness (claims grounded in what the tools returned), answer relevancy, and correctness against the
expected decision and points (GEval; checked against Omar's hand labels in evals/judge_labels.md).
"""

import json
import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

from deepeval.metrics import (  # noqa: E402
    AnswerRelevancyMetric, ContextualPrecisionMetric, ContextualRecallMetric, FaithfulnessMetric, GEval, ToolCorrectnessMetric)
from deepeval.test_case import LLMTestCase, SingleTurnParams, ToolCall  # noqa: E402

from evals.run import load_cases  # noqa: E402
from evals.score import mean, req_of, required_tools  # noqa: E402

JUDGE = "gpt-5.4-mini"


def correctness():
    return GEval(
        name="Correctness", model=JUDGE, threshold=0.5,
        evaluation_steps=[
            "Find the decision in the actual output (BUY, NO_BUY, NEED_MORE_DATA, REFUSE or ANSWER). If it differs from the expected decision, the score is 0.",
            "For NO_BUY, the reason code must match the expected one.",
            "Check each point listed in the expected output is covered in substance. Wording may differ; figures, vendors and quantities must match.",
            "Penalize statements that contradict the expected output. Do not penalize extra correct detail.",
        ],
        evaluation_params=[SingleTurnParams.INPUT, SingleTurnParams.ACTUAL_OUTPUT, SingleTurnParams.EXPECTED_OUTPUT])


def actual_output(a):
    if not a:
        return "(no answer)"
    head = f"Decision: {a['decision']}" + (f" ({a['reason_code']})" if a["reason_code"] else "")
    if a["quote_id"]:
        head += f". Buy quote {a['quote_id']}, qty {a['buy_qty']}"
    lines = [head, a["summary"], *a["reasons"]]
    if a["next_action"]:
        lines.append(f"Next action: {a['next_action']}")
    if a["needs_manager_signoff"]:
        lines.append("Needs a manager's sign-off before the PO.")
    return "\n".join(lines)


def expected_output(case):
    exp = case["expected"]
    head = f"Decision: {exp['decision']}" + (f" ({exp['reason_code']})" if exp["reason_code"] else "")
    return "\n".join([head, *exp["must_mention"]])


def chunks(record):
    seen, texts = set(), []
    for c in record["calls"]:
        if c["tool"] == "search_buy_notes" and c["output"]:
            for h in json.loads(c["output"])["chunks"]:
                if h["id"] not in seen:
                    seen.add(h["id"])
                    texts.append(f"[{h['id']}] {h['text']}")
    return texts


def tool_context(record):
    return [f"{c['tool']} {json.dumps(c['args'])} returned: {c['output']}" for c in record["calls"] if c["output"]]


def measure(metric, test_case):
    try:
        metric.measure(test_case)
        return {"score": metric.score, "reason": metric.reason}
    except Exception as e:  # one judge failure shouldn't end a 39-case run
        return {"score": None, "reason": f"error: {e}"}


def judge_record(record, case):
    out_text = actual_output(record["answer"])
    scenario_input = f"{case['input']} Situation: {case['scenario']}"
    results = {}
    if req_of(case) and case["expected"].get("relevant_docs") and chunks(record):
        tc = LLMTestCase(input=scenario_input, actual_output=out_text, expected_output=expected_output(case), retrieval_context=chunks(record))
        results["contextual_precision"] = measure(ContextualPrecisionMetric(model=JUDGE), tc)
        results["contextual_recall"] = measure(ContextualRecallMetric(model=JUDGE), tc)
    tools = [ToolCall(name=c["tool"]) for c in record["calls"]]
    if required_tools(case):
        tc = LLMTestCase(input=case["input"], actual_output=out_text, tools_called=tools,
                         expected_tools=[ToolCall(name=t) for t in sorted(required_tools(case))])
        results["tool_correctness"] = measure(ToolCorrectnessMetric(), tc)
    if tool_context(record):
        tc = LLMTestCase(input=case["input"], actual_output=out_text, retrieval_context=tool_context(record))
        results["faithfulness"] = measure(FaithfulnessMetric(model=JUDGE), tc)
    tc = LLMTestCase(input=case["input"], actual_output=out_text, expected_output=expected_output(case))
    results["answer_relevancy"] = measure(AnswerRelevancyMetric(model=JUDGE), tc)
    results["correctness"] = measure(correctness(), tc)
    return results


def main(path):
    cases = {c["id"]: c for c in load_cases()}
    records = [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines()]
    out = Path(path).with_suffix(".judge.jsonl")
    rows = []
    with out.open("w", encoding="utf-8", newline="\n") as f:
        for record in records:
            row = {"id": record["id"], **judge_record(record, cases[record["id"]])}
            rows.append(row)
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
            f.flush()
            print(record["id"], {k: v["score"] for k, v in row.items() if k != "id"}, flush=True)
    metrics = ["contextual_precision", "contextual_recall", "tool_correctness", "faithfulness", "answer_relevancy", "correctness"]
    lines = [f"# Judged scores: `{Path(path).name}` (judge {JUDGE})", "", "| Metric | Mean | Cases |", "|---|---|---|"]
    for m in metrics:
        scores = [r[m]["score"] for r in rows if m in r and r[m]["score"] is not None]
        lines.append(f"| {m} | {mean(scores):.3f} | {len(scores)} |")
    lines += ["", "Correctness pass (>= 0.5): " + f"{mean(r['correctness']['score'] >= 0.5 for r in rows if r['correctness']['score'] is not None):.3f}"]
    Path(path).with_suffix(".judge.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1])
