"""FastAPI app: one chat page, a chat endpoint, and an approve/reject endpoint for saving a buyer override."""

from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import FileResponse
from langchain_core.messages import HumanMessage
from langgraph.types import Command
from pydantic import BaseModel

load_dotenv()

from app.agent import build_agent  # noqa: E402  (after load_dotenv, so the keys are set)
from app.retriever import build_dense  # noqa: E402
from app.tools import tavily_search  # noqa: E402

PAGE = Path(__file__).parent / "static" / "index.html"
state = {}


@asynccontextmanager
async def lifespan(app):
    state["agent"] = build_agent(build_dense(), tavily_search())
    yield


app = FastAPI(title="Buy Decision Agent", lifespan=lifespan)


class ChatIn(BaseModel):
    thread_id: str
    message: str


class ResumeIn(BaseModel):
    thread_id: str
    approve: bool


def turn_steps(messages):
    """The tool calls made since the buyer's last message, for the page and the evals."""
    last_human = max(i for i, m in enumerate(messages) if isinstance(m, HumanMessage))
    return [{"tool": c["name"], "args": c["args"]} for m in messages[last_human:] for c in getattr(m, "tool_calls", [])]


def reply(result):
    if result.interrupts:
        action = result.interrupts[0].value["action_requests"][0]
        return {"approval": {"tool": action["name"], "args": action["args"]}, "steps": turn_steps(result.value["messages"])}
    answer = result.value.get("structured_response")
    return {"answer": answer.model_dump() if answer else None,
            "text": None if answer else result.value["messages"][-1].text,
            "steps": turn_steps(result.value["messages"])}


@app.get("/")
def page():
    return FileResponse(PAGE)


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/chat")
def chat(body: ChatIn):
    config = {"configurable": {"thread_id": body.thread_id}}
    result = state["agent"].invoke({"messages": [{"role": "user", "content": body.message}]}, config=config, version="v2")
    return reply(result)


@app.post("/resume")
def resume(body: ResumeIn):
    config = {"configurable": {"thread_id": body.thread_id}}
    decision = {"type": "approve"} if body.approve else {"type": "reject", "message": "The buyer rejected saving this override."}
    result = state["agent"].invoke(Command(resume={"decisions": [decision]}), config=config, version="v2")
    return reply(result)
