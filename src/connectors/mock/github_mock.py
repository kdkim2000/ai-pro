"""GitHub Enterprise Mock Connector.

`data/mock/codebase/repo-*/` 아래 파일을 검색 대상으로 서빙한다. 실제 운영 코드베이스는
Java(Spring 1.0/SpringBoot)·C++ Builder·PowerBuilder·.NET·classic ASP가 섞인 폴리글랏
저장소 ~100개다(docs/DATA-AI-STRATEGY.md 검토 4·6) — 여기서는 언어 스택별 대표 저장소
소수를 표본으로 서빙한다. 최상위 디렉터리명이 곧 저장소(repo)명이다.

**ARCHITECTURE.md AD-019**: 실 연동에서는 이 저장소들을 사전 색인하지 않고 GitHub MCP
`search_code`를 라이브로 호출한다. 이 Mock은 그 라이브 호출을 흉내내는 것이지, P2가
만드는 사전 색인(BM25/Dense) 대상이 아니다 — GitHub 코드는 P2 인덱싱 범위에서 제외되고
(P2는 두드림·Confluence 2개 컬렉션만 색인), 이 Mock은 P3의 "라이브 후보 생성 1단계"가
호출하는 대상이다.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any

from src.connectors.base import GitHubConnector
from src.connectors.mock._paths import MOCK_DATA_DIR

_CODEBASE_DIR = MOCK_DATA_DIR / "codebase"
_COMMITS_PATH = MOCK_DATA_DIR / "commits.json"

# AST 파서가 있는 언어(Java)와 없는 언어(PowerBuilder·C++Builder·ASP·.NET 전부)를
# 구분하지 않고 전부 텍스트로 서빙한다 — 청킹 전략의 차이는 P2가 다룬다
# (docs/ARCHITECTURE.md AD-014: Java만 AST, 나머지는 구조적 fallback).
_CODE_EXTENSIONS = ("*.java", "*.cs", "*.cpp", "*.h", "*.asp", "*.txt")


class GitHubMockConnector(GitHubConnector):
    def __init__(self):
        self._files: dict[str, str] = {}
        for pattern in _CODE_EXTENSIONS:
            for path in sorted(_CODEBASE_DIR.rglob(pattern)):
                rel_path = path.relative_to(_CODEBASE_DIR).as_posix()
                self._files[rel_path] = path.read_text(encoding="utf-8")
        self._commits: list[dict[str, Any]] = json.loads(_COMMITS_PATH.read_text(encoding="utf-8"))

    @staticmethod
    def _repo_of(rel_path: str) -> str:
        return rel_path.split("/", 1)[0]

    def search_code(self, query: str, per_page: int = 30) -> list[dict[str, Any]]:
        query_lower = query.lower()
        hits = [
            {
                "file_path": path,
                "content": content,
                "repo": self._repo_of(path),
                "sha": hashlib.sha1(content.encode("utf-8")).hexdigest()[:7],
            }
            for path, content in self._files.items()
            if query_lower in content.lower()
        ]
        return hits[:per_page]

    def get_file_contents(
        self, repo: str, path: str | None = None, ref: str | None = None
    ) -> str | list[dict[str, Any]]:
        if path is None:
            prefix = f"{repo}/"
        else:
            full_key = f"{repo}/{path}"
            if full_key in self._files:
                return self._files[full_key]
            prefix = full_key if full_key.endswith("/") else f"{full_key}/"

        matches = [p for p in self._files if p.startswith(prefix)]
        if not matches:
            raise KeyError(f"{repo}:{path}")
        return [{"path": p, "type": "file"} for p in matches]

    def search_repositories(self, query: str) -> list[str]:
        query_lower = query.lower()
        matches = {
            self._repo_of(path)
            for path, content in self._files.items()
            if query_lower in path.lower() or query_lower in content.lower()
        }
        return sorted(matches)

    def list_commits(
        self, repo: str, author: str | None = None, per_page: int = 30
    ) -> list[dict[str, Any]]:
        results = [c for c in self._commits if repo in c["repos"]]
        if author is not None:
            results = [c for c in results if c["author"] == author]
        return results[:per_page]

    def get_commit(self, repo: str, sha: str) -> dict[str, Any] | None:
        for commit in self._commits:
            if commit["sha"] == sha and repo in commit["repos"]:
                return commit
        return None
