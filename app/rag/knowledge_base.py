from __future__ import annotations

import math
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from app.config import get_settings

TOKEN_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9$%.,-]*")


@dataclass(frozen=True)
class Chunk:
    source: str
    page: int
    text: str


def _tokens(text: str) -> list[str]:
    return [t.lower().strip(".,;:()[]{}\"'") for t in TOKEN_RE.findall(text) if len(t) > 2]


def _chunk_text(text: str, size: int = 1200, overlap: int = 180) -> list[str]:
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return []
    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = min(start + size, len(text))
        chunks.append(text[start:end].strip())
        if end == len(text):
            break
        start = max(0, end - overlap)
    return chunks


class KnowledgeBase:
    def __init__(self, docs_dir: Path):
        self.docs_dir = docs_dir
        self.chunks: list[Chunk] = []
        self._doc_freq: dict[str, int] = {}
        self._chunk_terms: list[dict[str, int]] = []

    def load(self) -> None:
        try:
            from pypdf import PdfReader
        except Exception as exc:  # pragma: no cover
            raise RuntimeError("pypdf is required to load the Amazon knowledge base") from exc

        if not self.docs_dir.exists():
            raise FileNotFoundError(f"Knowledge base folder not found: {self.docs_dir}")

        chunks: list[Chunk] = []
        for pdf_path in sorted(self.docs_dir.glob("*.pdf")):
            reader = PdfReader(str(pdf_path))
            for page_number, page in enumerate(reader.pages, start=1):
                page_text = page.extract_text() or ""
                for part in _chunk_text(page_text):
                    chunks.append(Chunk(source=pdf_path.name, page=page_number, text=part))

        self.chunks = chunks
        self._index()

    def _index(self) -> None:
        doc_freq: dict[str, int] = {}
        chunk_terms: list[dict[str, int]] = []
        for chunk in self.chunks:
            counts: dict[str, int] = {}
            for token in _tokens(chunk.text):
                counts[token] = counts.get(token, 0) + 1
            chunk_terms.append(counts)
            for token in counts:
                doc_freq[token] = doc_freq.get(token, 0) + 1
        self._doc_freq = doc_freq
        self._chunk_terms = chunk_terms

    def search(self, query: str, k: int = 5) -> list[Chunk]:
        if not self.chunks:
            self.load()
        query_tokens = _tokens(query)
        if not query_tokens:
            return []
        total = max(len(self.chunks), 1)
        scores: list[tuple[float, int]] = []
        for idx, counts in enumerate(self._chunk_terms):
            score = 0.0
            length_norm = math.sqrt(sum(v * v for v in counts.values())) or 1.0
            for token in query_tokens:
                tf = counts.get(token, 0)
                if not tf:
                    continue
                idf = math.log((1 + total) / (1 + self._doc_freq.get(token, 0))) + 1
                score += (tf / length_norm) * idf
            if score:
                scores.append((score, idx))
        scores.sort(reverse=True)
        return [self.chunks[idx] for _, idx in scores[:k]]


@lru_cache(maxsize=1)
def get_knowledge_base() -> KnowledgeBase:
    settings = get_settings()
    kb = KnowledgeBase(settings.docs_path)
    kb.load()
    return kb
