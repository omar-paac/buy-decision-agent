"""The agent graph builds and the app serves its page. No API calls: the model is never invoked here."""

from fastapi.testclient import TestClient
from langchain_openai import ChatOpenAI

from app.agent import MODEL, Recommendation, build_agent
from app.main import app


def test_agent_builds_with_all_tools():
    agent = build_agent(lambda q, k: [], lambda q: {"results": []}, model=ChatOpenAI(model=MODEL, api_key="sk-test"))
    assert "tools" in agent.get_graph().nodes


def test_answer_schema_fields():
    assert list(Recommendation.model_fields) == ["decision", "reason_code", "quote_id", "buy_qty", "needs_manager_signoff",
                                                  "next_action", "summary", "reasons", "sources"]


def test_page_and_health():
    client = TestClient(app)  # no `with`: startup (which builds the index with the API) does not run
    assert client.get("/health").json() == {"ok": True}
    page = client.get("/")
    assert page.status_code == 200 and "Buy Decision Agent" in page.text


def test_guard_stops_a_buy_the_rules_reject():
    from app.agent import Recommendation, guard

    def buy(quote_id, qty):
        return Recommendation(decision="BUY", reason_code=None, quote_id=quote_id, buy_qty=qty, needs_manager_signoff=False,
                              next_action=None, summary="Buy it.", reasons=["Cheapest."], sources=[])

    ok = buy("Q-1001-1", 200)
    assert guard(ok) is ok
    for quote_id, qty, why in [("Q-1032-1", 500, "NAS1149F0463P"), ("Q-1015-1", 60, "0 units"),
                               ("Q-1002-1", 50, "fails PRICE"), ("Q-1001-1", 999, "not within"), ("Q-9999-9", 1, "no quote")]:
        checked = guard(buy(quote_id, qty))
        assert checked.decision == "NEED_MORE_DATA" and checked.quote_id is None
        assert checked.reasons[0].startswith("Guardrail:") and why in checked.reasons[0]
    no_buy = buy("Q-1002-1", 50).model_copy(update={"decision": "NO_BUY", "reason_code": "PRICE"})
    assert guard(no_buy) is no_buy


def scripted_agent(*calls):
    """The real graph with a scripted model: each call is one model turn, a (tool name, args) tool call."""
    from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
    from langchain_core.messages import AIMessage

    from app.agent import build_agent

    class Fake(GenericFakeChatModel):
        def bind_tools(self, tools, **kw):
            return self

    turns = [AIMessage(content="", tool_calls=[{"name": name, "args": args, "id": f"c{i}"}]) for i, (name, args) in enumerate(calls)]
    return build_agent(lambda q: [], lambda q: {"results": []}, model=Fake(messages=iter(turns)))


def answer(decision, **fields):
    return {"decision": decision, "reason_code": None, "quote_id": None, "buy_qty": None, "needs_manager_signoff": False,
            "next_action": None, "summary": "Done.", "reasons": [], "sources": []} | fields


def test_guard_runs_inside_the_graph():
    """A scripted model insists on buying the wrong part number; the answer that comes out is NEED_MORE_DATA."""
    agent = scripted_agent(("Recommendation", answer("BUY", quote_id="Q-1032-1", buy_qty=500)))
    out = agent.invoke({"messages": [{"role": "user", "content": "Should we buy REQ-1032?"}]},
                       {"configurable": {"thread_id": "t"}}, version="v2")
    checked = out.value["structured_response"]
    assert checked.decision == "NEED_MORE_DATA" and "NAS1149F0463P" in checked.reasons[0]


def test_override_waits_for_the_buyer():
    """Saving to long-term memory pauses the run; nothing is saved unless the buyer approves.
    Either way the reply that follows is the model's answer, not the off-topic refusal."""
    from langgraph.types import Command

    save = {"subject": "vendor", "key": "Brightwater Aero", "override": "Get a written ship date.", "why": "Shipped late."}
    ask = {"messages": [{"role": "user", "content": "Remember: get a written ship date from Brightwater."}]}
    for decision, saved in [({"type": "reject", "message": "No."}, False), ({"type": "approve"}, True)]:
        agent = scripted_agent(("save_buyer_override", save), ("Recommendation", answer("ANSWER")))
        config = {"configurable": {"thread_id": decision["type"]}}
        out = agent.invoke(ask, config, version="v2")
        assert out.interrupts[0].value["action_requests"][0]["name"] == "save_buyer_override"
        assert agent.store.get(("overrides",), "Brightwater Aero") is None  # paused: not saved yet
        out = agent.invoke(Command(resume={"decisions": [decision]}), config, version="v2")
        assert (agent.store.get(("overrides",), "Brightwater Aero") is not None) is saved
        assert out.value["structured_response"].decision == "ANSWER"


def test_every_refusal_gets_the_fixed_out_of_scope_reply():
    """The model decides REFUSE; the code writes the reply, so no off-topic advice reaches the buyer (the Week 2 fixed decline)."""
    from app.agent import NOT_IN_SCOPE

    advice = answer("REFUSE", summary="I can't give medical advice, but see a clinician if you feel numbness.",
                    reasons=["Back pain has many causes."], sources=["https://example.com/back-pain"])
    agent = scripted_agent(("Recommendation", advice))
    out = agent.invoke({"messages": [{"role": "user", "content": "how can i fix my back pain?"}]},
                       {"configurable": {"thread_id": "t"}}, version="v2")
    got = out.value["structured_response"]
    assert got.decision == "REFUSE" and got.summary == NOT_IN_SCOPE
    assert got.reasons == [] and got.sources == []
    assert NOT_IN_SCOPE.startswith("This is out of scope for this app.")


def test_an_answer_needs_a_web_search():
    """An ANSWER with no web_search behind it (a banana bread recipe), or about no part number (the World Cup), comes out as REFUSE; a part question with a search stays."""
    recipe = answer("ANSWER", summary="Here's a banana bread recipe.")
    agent = scripted_agent(("Recommendation", recipe))
    out = agent.invoke({"messages": [{"role": "user", "content": "A good banana bread recipe?"}]},
                       {"configurable": {"thread_id": "t"}}, version="v2")
    from app.agent import NOT_IN_SCOPE
    assert out.value["structured_response"].decision == "REFUSE" and out.value["structured_response"].summary == NOT_IN_SCOPE

    agent = scripted_agent(("web_search", {"query": "2022 World Cup winner"}), ("Recommendation", answer("ANSWER", sources=["https://example.com"])))
    out = agent.invoke({"messages": [{"role": "user", "content": "Who won the 2022 World Cup?"}]},
                       {"configurable": {"thread_id": "t"}}, version="v2")
    assert out.value["structured_response"].decision == "REFUSE" and out.value["structured_response"].summary == NOT_IN_SCOPE

    agent = scripted_agent(("web_search", {"query": "NAS1611-011"}), ("Recommendation", answer("ANSWER", sources=["https://example.com"])))
    out = agent.invoke({"messages": [{"role": "user", "content": "What is NAS1611-011?"}]},
                       {"configurable": {"thread_id": "t"}}, version="v2")
    assert out.value["structured_response"].decision == "ANSWER"
