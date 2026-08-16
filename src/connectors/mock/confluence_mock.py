"""Confluence Mock Connector.

실제 Confluence는 REST API가 아니라 **Confluence MCP**(13개 tool)로만 접근한다. 이
Mock은 그중 RAG 동기화(사내 참조 가이드 §4.1)에 실제로 쓰이는 4개 tool —
`searchContent`(CQL)·`getPageByID`·`getChild`·`getSpaceInfoAll` — 을
`data/mock/confluence/*.md` + `_metadata.json`으로 흉내낸다.

CQL은 전체 문법이 아니라 실제로 관측된 사용 패턴(§2·§4.4)의 부분집합만 지원한다:
`space = 'X'`, `title ~ 'Y'`, `label = Z`, `creator = 'W'`,
`lastmodified > now('-Nd')`, `ORDER BY lastmodified DESC`. 조건은 전부 AND로 결합된다.
"""

from __future__ import annotations

import json
import re
from datetime import date, timedelta
from typing import Any

from src.connectors.base import ConfluenceConnector
from src.connectors.mock._paths import MOCK_DATA_DIR

_CONFLUENCE_DIR = MOCK_DATA_DIR / "confluence"


class ConfluenceMockConnector(ConfluenceConnector):
    def __init__(self):
        with open(_CONFLUENCE_DIR / "_metadata.json", "r", encoding="utf-8") as f:
            raw_meta = json.load(f)
        self._metadata: dict[str, dict[str, Any]] = {
            k: v for k, v in raw_meta.items() if not k.startswith("_")
        }

        self._content: dict[str, str] = {}
        for path in sorted(_CONFLUENCE_DIR.glob("*.md")):
            title = path.stem
            if title in self._metadata:
                self._content[title] = path.read_text(encoding="utf-8")

        self._by_id: dict[str, str] = {meta["id"]: title for title, meta in self._metadata.items()}

    def _summary(self, title: str) -> dict[str, Any]:
        meta = self._metadata[title]
        return {
            "id": meta["id"],
            "title": title,
            "space_key": meta["space_key"],
            "last_modified": meta["last_modified"],
        }

    def _detail(self, title: str) -> dict[str, Any]:
        meta = self._metadata[title]
        return {
            "id": meta["id"],
            "title": title,
            "space_key": meta["space_key"],
            "version": meta["version"],
            "body_html": self._content[title],
            "created_by": meta["created_by"],
            "created_date": meta["created_date"],
        }

    def search_content(self, cql: str, limit: int = 25, start: int = 0) -> list[dict[str, Any]]:
        candidates = list(self._metadata.keys())

        if m := re.search(r"space\s*=\s*'([^']+)'", cql):
            space = m.group(1)
            candidates = [t for t in candidates if self._metadata[t]["space_key"] == space]

        if m := re.search(r"title\s*~\s*'([^']+)'", cql):
            keyword = m.group(1).lower()
            candidates = [
                t for t in candidates
                if keyword in t.lower() or keyword in self._content.get(t, "").lower()
            ]

        if m := re.search(r"label\s*=\s*'?(\w+)'?", cql):
            label = m.group(1)
            candidates = [t for t in candidates if label in self._metadata[t].get("labels", [])]

        if m := re.search(r"creator\s*=\s*'([^']+)'", cql):
            creator = m.group(1)
            candidates = [t for t in candidates if self._metadata[t]["created_by"] == creator]

        if m := re.search(r"lastmodified\s*>\s*now\('-(\d+)d'\)", cql):
            days = int(m.group(1))
            # 실제 CQL과 동일하게 wall-clock "지금" 기준으로 계산한다.
            cutoff = date.today() - timedelta(days=days)
            candidates = [
                t for t in candidates
                if date.fromisoformat(self._metadata[t]["last_modified"]) > cutoff
            ]

        if "order by lastmodified desc" in cql.lower():
            candidates.sort(key=lambda t: self._metadata[t]["last_modified"], reverse=True)

        results = [self._summary(t) for t in candidates]
        return results[start : start + limit]

    def get_page_by_id(
        self, page_id: str, expand: str = "body.storage,history,space,version"
    ) -> dict[str, Any] | None:
        title = self._by_id.get(page_id)
        if title is None:
            return None
        return self._detail(title)

    def get_child(self, page_id: str, limit: int = 25, start: int = 0) -> list[dict[str, Any]]:
        # 목업은 평면 구조(스페이스당 페이지 목록)라 하위 페이지 개념이 없다 — 항상 빈 목록.
        # 실 연동 시 트리 구조가 있는 스페이스에서는 실제 하위 페이지가 반환된다.
        return []

    def get_space_info_all(self, limit: int = 10, start: int = 0) -> list[dict[str, Any]]:
        spaces = sorted({meta["space_key"] for meta in self._metadata.values()})
        results = [{"key": key, "name": key} for key in spaces]
        return results[start : start + limit]
