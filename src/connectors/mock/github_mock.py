"""GitHub Enterprise Mock Connector. data/mock/codebase/ 아래 .py 파일을 색인 대상으로 서빙한다."""

from __future__ import annotations

from typing import Any

from src.connectors.base import GitHubConnector
from src.connectors.mock._paths import MOCK_DATA_DIR

_CODEBASE_DIR = MOCK_DATA_DIR / "codebase"
_REPO_NAME = "mock/production-system"


class GitHubMockConnector(GitHubConnector):
    def __init__(self):
        self._files: dict[str, str] = {}
        for path in sorted(_CODEBASE_DIR.rglob("*.py")):
            rel_path = path.relative_to(_CODEBASE_DIR).as_posix()
            self._files[rel_path] = path.read_text(encoding="utf-8")

    def list_files(self, path_prefix: str = "") -> list[str]:
        return [p for p in self._files if p.startswith(path_prefix)]

    def read_file(self, file_path: str) -> str:
        return self._files[file_path]

    def search_code(self, query: str, top_k: int = 10) -> list[dict[str, Any]]:
        query_lower = query.lower()
        hits = [
            {"file_path": path, "content": content, "repo": _REPO_NAME}
            for path, content in self._files.items()
            if query_lower in content.lower()
        ]
        return hits[:top_k]
