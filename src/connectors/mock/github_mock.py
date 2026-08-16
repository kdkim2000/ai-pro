"""GitHub Enterprise Mock Connector.

`data/mock/codebase/repo-*/` 아래 파일을 색인 대상으로 서빙한다. 실제 운영 코드베이스는
Java(Spring 1.0/SpringBoot)·C++ Builder·PowerBuilder·.NET·classic ASP가 섞인 폴리글랏
저장소 ~100개다(docs/DATA-AI-STRATEGY.md 검토 4·6) — 여기서는 언어 스택별 대표 저장소
소수를 표본으로 색인한다. 최상위 디렉터리명이 곧 저장소(repo)명이다.
"""

from __future__ import annotations

from typing import Any

from src.connectors.base import GitHubConnector
from src.connectors.mock._paths import MOCK_DATA_DIR

_CODEBASE_DIR = MOCK_DATA_DIR / "codebase"

# AST 파서가 있는 언어(Java)와 없는 언어(PowerBuilder·C++Builder·ASP·.NET 전부)를
# 구분하지 않고 전부 텍스트로 색인한다 — 청킹 전략의 차이는 P2가 다룬다
# (docs/ARCHITECTURE.md AD-014: Java만 AST, 나머지는 구조적 fallback).
_CODE_EXTENSIONS = ("*.java", "*.cs", "*.cpp", "*.h", "*.asp", "*.txt")


class GitHubMockConnector(GitHubConnector):
    def __init__(self):
        self._files: dict[str, str] = {}
        for pattern in _CODE_EXTENSIONS:
            for path in sorted(_CODEBASE_DIR.rglob(pattern)):
                rel_path = path.relative_to(_CODEBASE_DIR).as_posix()
                self._files[rel_path] = path.read_text(encoding="utf-8")

    @staticmethod
    def _repo_of(rel_path: str) -> str:
        return rel_path.split("/", 1)[0]

    def list_files(self, path_prefix: str = "") -> list[str]:
        return [p for p in self._files if p.startswith(path_prefix)]

    def read_file(self, file_path: str) -> str:
        return self._files[file_path]

    def search_code(self, query: str, top_k: int = 10) -> list[dict[str, Any]]:
        query_lower = query.lower()
        hits = [
            {"file_path": path, "content": content, "repo": self._repo_of(path)}
            for path, content in self._files.items()
            if query_lower in content.lower()
        ]
        return hits[:top_k]

    def list_repos(self) -> list[str]:
        return sorted({self._repo_of(p) for p in self._files})
