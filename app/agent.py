from __future__ import annotations

import json
import re
from datetime import date
from functools import lru_cache
from typing import Any, AsyncIterator, TypedDict
from uuid import uuid4

from langfuse import propagate_attributes

from app.config import Settings, get_settings
from app.observability.langfuse import build_callbacks, get_langfuse_client
from app.tools.stock_tools import (
    TOOLS,
    retrieve_amazon_financial_documents,
    retrieve_historical_stock_price,
    retrieve_realtime_stock_price,
)

SYSTEM_PROMPT = """You are an AI finance research agent focused on Amazon (AMZN).
Use tools for prices, historical market data, and Amazon source documents.
Always cite the data source in the answer: yfinance for market prices and the Amazon document name/page for document facts.
If a user asks for analyst predictions and the available documents do not include analyst predictions, say that the provided documents do not contain analyst forecasts instead of inventing them.
For questions like 'Q4 last year', infer the year from the current date unless the user provides a year.
Keep answers concise, factual, and transparent about real-time data freshness.
"""


class LocalState(TypedDict, total=False):
    question: str
    answer: str


def _json_safe(value: Any) -> Any:
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    if isinstance(value, dict):
        return {str(k): _json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple, set)):
        return [_json_safe(v) for v in value]
    if hasattr(value, "content"):
        return {"type": value.__class__.__name__, "content": getattr(value, "content", None)}
    return str(value)


def _q4_last_year_range(today: date | None = None) -> tuple[str, str]:
    today = today or date.today()
    year = today.year - 1
    return f"{year}-10-01", f"{year + 1}-01-01"


def _build_llm(settings: Settings):
    if settings.llm_provider == "bedrock":
        from langchain_aws import ChatBedrockConverse

        return ChatBedrockConverse(model_id=settings.bedrock_model_id, region_name=settings.aws_region)
    if settings.llm_provider == "openai":
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(model=settings.openai_model, temperature=0)
    raise ValueError(f"Unsupported LLM_PROVIDER={settings.llm_provider!r}; use bedrock, openai, or local")


@lru_cache(maxsize=1)
def get_react_agent():
    from langgraph.prebuilt import create_react_agent

    settings = get_settings()
    llm = _build_llm(settings)
    return create_react_agent(llm, TOOLS, prompt=SYSTEM_PROMPT)


@lru_cache(maxsize=1)
def get_local_graph():
    from langgraph.graph import END, START, StateGraph

    async def answer_node(state: LocalState) -> LocalState:
        question = state["question"]
        q = question.lower()
        pieces: list[str] = []

        if any(word in q for word in ["right now", "current price", "price for amazon", "stock price"]):
            try:
                pieces.append("Realtime price: " + retrieve_realtime_stock_price.invoke({"ticker": "AMZN"}))
            except Exception as exc:
                pieces.append(f"Realtime price unavailable locally: {exc}")

        if "q4" in q or "historical" in q or "last year" in q:
            start, end = _q4_last_year_range()
            try:
                pieces.append(
                    f"Historical prices for Q4 {start[:4]}: "
                    + retrieve_historical_stock_price.invoke(
                        {"ticker": "AMZN", "start_date": start, "end_date": end, "interval": "1d"}
                    )
                )
            except Exception as exc:
                pieces.append(f"Historical prices unavailable locally: {exc}")

        if any(word in q for word in ["office space", "ai business", "analyst", "reports", "owned", "2024"]):
            pieces.append("Document retrieval: " + retrieve_amazon_financial_documents.invoke({"query": question}))

        if not pieces:
            pieces.append("Local mode can exercise tools, but production answers should run with LLM_PROVIDER=bedrock or openai.")
        return {"answer": "\n\n".join(pieces)}

    graph = StateGraph(LocalState)
    graph.add_node("local_answer", answer_node)
    graph.add_edge(START, "local_answer")
    graph.add_edge("local_answer", END)
    return graph.compile()


async def stream_agent(question: str, user_claims: dict[str, Any] | None = None, session_id: str | None = None) -> AsyncIterator[dict[str, Any]]:
    settings = get_settings()
    sid = session_id or str(uuid4())
    user_id = (user_claims or {}).get("sub") or (user_claims or {}).get("username")
    trace_tags = [settings.app_name, f"provider:{settings.llm_provider}", "workflow:agent", "endpoint:chat-stream"]
    trace_metadata = {
        "app": settings.app_name,
        "llm_provider": settings.llm_provider,
        "aws_region": settings.aws_region,
    }
    if user_id:
        trace_metadata["user_sub"] = user_id

    config = {
        "configurable": {"thread_id": sid},
        "metadata": {
            "session_id": sid,
            "user_sub": user_id,
            "app": settings.app_name,
            "langfuse_session_id": sid,
            "langfuse_user_id": user_id,
            "langfuse_tags": trace_tags,
        },
        "run_name": "amzn-agent-turn",
        "callbacks": build_callbacks(),
    }

    client = get_langfuse_client()
    propagated_attributes = {
        "session_id": sid,
        "tags": trace_tags,
        "metadata": trace_metadata,
    }
    if user_id:
        propagated_attributes["user_id"] = user_id

    try:
        if client is not None:
            with client.start_as_current_observation(
                as_type="span",
                name="amzn-agent-turn",
                input={"query": question},
            ) as root_span:
                try:
                    with propagate_attributes(**propagated_attributes):
                        yield {"type": "metadata", "session_id": sid, "llm_provider": settings.llm_provider}

                        if settings.llm_provider == "local":
                            graph = get_local_graph()
                            async for update in graph.astream({"question": question}, config=config, stream_mode="updates"):
                                yield {"type": "langgraph_update", "data": _json_safe(update)}
                            root_span.update(output={"status": "completed", "provider": settings.llm_provider})
                            return

                        graph = get_react_agent()
                        inputs = {"messages": [("user", question)]}
                        async for update in graph.astream(inputs, config=config, stream_mode="updates"):
                            yield {"type": "langgraph_update", "data": _json_safe(update)}
                        root_span.update(output={"status": "completed", "provider": settings.llm_provider})
                        return
                except Exception as exc:
                    root_span.update(
                        level="ERROR",
                        status_message=str(exc),
                        output={"status": "error", "provider": settings.llm_provider},
                    )
                    raise

        yield {"type": "metadata", "session_id": sid, "llm_provider": settings.llm_provider}

        if settings.llm_provider == "local":
            graph = get_local_graph()
            async for update in graph.astream({"question": question}, config=config, stream_mode="updates"):
                yield {"type": "langgraph_update", "data": _json_safe(update)}
            return

        graph = get_react_agent()
        inputs = {"messages": [("user", question)]}
        async for update in graph.astream(inputs, config=config, stream_mode="updates"):
            yield {"type": "langgraph_update", "data": _json_safe(update)}
    except Exception as exc:
        raise
