"""Run the agent on the test set; save one JSON line per case: the answer, every tool call with its output, tokens, cost, latency.

    uv run python -m evals.run --out evals/results/baseline.jsonl
    uv run python -m evals.run --out evals/results/try.jsonl --cases S01,T02
"""

import argparse
import json
import time
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

from langchain_core.messages import AIMessage, ToolMessage  # noqa: E402

from app.agent import build_agent  # noqa: E402
from app.retriever import build  # noqa: E402
from app.tools import tavily_search  # noqa: E402

EVALS = Path(__file__).parent
# $ per 1M tokens, gpt-5.4-mini (OpenAI model page, checked 2026-12-19). Tavily basic search: 1 credit, $0.008 pay-as-you-go.
PRICE = {"input": 0.75, "cached": 0.075, "output": 4.50}
TAVILY_PER_SEARCH = 0.008


def load_cases():
    return [json.loads(line) for name in ("seed.jsonl", "testset.jsonl") for line in (EVALS / name).read_text(encoding="utf-8").splitlines()]


def usage(messages):
    tokens = {"input": 0, "cached": 0, "output": 0}
    for m in messages:
        if isinstance(m, AIMessage) and m.usage_metadata:
            tokens["input"] += m.usage_metadata["input_tokens"]
            tokens["output"] += m.usage_metadata["output_tokens"]
            tokens["cached"] += m.usage_metadata.get("input_token_details", {}).get("cache_read", 0)
    return tokens


def run_case(agent, case, tag):
    config = {"configurable": {"thread_id": f"{tag}-{case['id']}"}, "tags": ["eval", tag]}
    start = time.perf_counter()
    result = agent.invoke({"messages": [{"role": "user", "content": case["input"]}]}, config=config, version="v2")
    latency = time.perf_counter() - start
    messages = result.value["messages"]
    outputs = {m.tool_call_id: m.content for m in messages if isinstance(m, ToolMessage)}
    calls = [{"tool": c["name"], "args": c["args"], "output": outputs.get(c["id"])}
             for m in messages if isinstance(m, AIMessage) for c in m.tool_calls]
    tokens = usage(messages)
    web_calls = sum(c["tool"] == "web_search" for c in calls)
    cost = ((tokens["input"] - tokens["cached"]) * PRICE["input"] + tokens["cached"] * PRICE["cached"]
            + tokens["output"] * PRICE["output"]) / 1e6 + web_calls * TAVILY_PER_SEARCH
    answer = result.value.get("structured_response")
    return {"id": case["id"], "input": case["input"], "answer": answer.model_dump() if answer else None,
            "interrupted": bool(result.interrupts), "calls": calls, "model_calls": sum(isinstance(m, AIMessage) for m in messages),
            "tokens": tokens, "cost_usd": round(cost, 5), "latency_s": round(latency, 2)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    parser.add_argument("--cases", help="comma-separated case ids; default all")
    parser.add_argument("--tag", default=time.strftime("%H%M%S"), help="thread id prefix, so reruns don't share memory")
    parser.add_argument("--retriever", default="dense", choices=["dense", "bm25", "hybrid"])
    args = parser.parse_args()

    cases = load_cases()
    if args.cases:
        cases = [c for c in cases if c["id"] in args.cases.split(",")]
    agent = build_agent(build(args.retriever), tavily_search())
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8", newline="\n") as f:
        for case in cases:
            record = run_case(agent, case, args.tag)
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
            f.flush()
            a = record["answer"] or {}
            print(f'{case["id"]}: {a.get("decision")} {a.get("reason_code") or ""} (expected {case["expected"]["decision"]}) '
                  f'{record["latency_s"]}s ${record["cost_usd"]}', flush=True)


if __name__ == "__main__":
    main()
