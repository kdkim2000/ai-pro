"""Confluence Mock Connector. data/mock/confluence/ 아래 .md 문서를 서빙한다."""

from __future__ import annotations

from typing import Any

from src.connectors.base import ConfluenceConnector
from src.connectors.mock._paths import MOCK_DATA_DIR

_CONFLUENCE_DIR = MOCK_DATA_DIR / "confluence"
_DEFAULT_SPACE = "PROD-DEV"


class ConfluenceMockConnector(ConfluenceConnector):
    def __init__(self):
        self._pages: dict[str, str] = {}
        for path in sorted(_CONFLUENCE_DIR.glob("*.md")):
            title = path.stem
            self._pages[title] = path.read_text(encoding="utf-8")

    def list_pages(self, space_key: str | None = None) -> list[str]:
        return list(self._pages.keys())

    def search_docs(self, query: str, space_key: str | None = None, top_k: int = 10) -> list[dict[str, Any]]:
        query_lower = query.lower()
        hits = [
            {"title": title, "content": content, "space_key": _DEFAULT_SPACE}
            for title, content in self._pages.items()
            if query_lower in content.lower() or query_lower in title.lower()
        ]
        return hits[:top_k]
