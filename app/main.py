from __future__ import annotations

import json
from typing import Any, AsyncIterator

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from app.agent import stream_agent
from app.auth import require_user
from app.config import get_settings
from app.observability.langfuse import flush_langfuse, get_langfuse_client
from app.rag.knowledge_base import get_knowledge_base


class ChatRequest(BaseModel):
    query: str = Field(..., min_length=1, description="User question for the AMZN research agent")
    session_id: str | None = Field(default=None, description="Optional conversation/session identifier")


app = FastAPI(title="AMZN Stock Research Agent", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup() -> None:
    get_knowledge_base()
    get_langfuse_client()


@app.on_event("shutdown")
async def shutdown() -> None:
    flush_langfuse()


def _sse(event: str, data: Any) -> str:
    return f"event: {event}\ndata: {json.dumps(data, default=str)}\n\n"


async def _event_stream(request: ChatRequest, claims: dict[str, Any]) -> AsyncIterator[str]:
    try:
        async for event in stream_agent(request.query, user_claims=claims, session_id=request.session_id):
            yield _sse(event.get("type", "agent"), event)
        yield _sse("done", {"ok": True})
    except Exception as exc:
        yield _sse("error", {"ok": False, "error": str(exc)})


@app.get("/ping")
async def ping() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/health")
async def health() -> dict[str, Any]:
    settings = get_settings()
    kb = get_knowledge_base()
    return {
        "status": "ok",
        "app": settings.app_name,
        "docs_dir": str(settings.docs_path),
        "chunks": len(kb.chunks),
        "auth_disabled": settings.cognito_auth_disabled,
        "llm_provider": settings.llm_provider,
    }


@app.post("/chat/stream")
async def chat_stream(request: ChatRequest, claims: dict[str, Any] = Depends(require_user)) -> StreamingResponse:
    return StreamingResponse(_event_stream(request, claims), media_type="text/event-stream")


@app.post("/invocations")
async def agentcore_invocations(request: ChatRequest, claims: dict[str, Any] = Depends(require_user)) -> StreamingResponse:
    """AgentCore-compatible invocation route.

    Bedrock AgentCore Runtime can expose this container route while the notebook can also call /chat/stream directly.
    """
    return StreamingResponse(_event_stream(request, claims), media_type="text/event-stream")
