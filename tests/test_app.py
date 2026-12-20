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
