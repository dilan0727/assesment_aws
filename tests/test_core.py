import datetime as dt

from app.agent import _q4_last_year_range
from app.rag.knowledge_base import KnowledgeBase


def test_q4_last_year_range():
    assert _q4_last_year_range(dt.date(2026, 4, 20)) == ("2025-10-01", "2026-01-01")


def test_knowledge_base_finds_office_space():
    kb = KnowledgeBase(docs_dir=__import__("pathlib").Path("base de conocimiento"))
    results = kb.search("office space owned North America 2024", k=3)
    text = " ".join(chunk.text for chunk in results)
    assert "Office space" in text or "office space" in text
    assert "9,104" in text
