"""Connector 추상 인터페이스 (PRD IR-001~004, ARCHITECTURE.md 원칙 P5).

사내 시스템(두드림·GitHub Enterprise·Confluence·Oracle 19c)은 이 인터페이스 뒤에
숨는다. PoC 단계에서는 `mock/` 구현체만 존재하며(CO-005), 실제 연동은 이 계약을
만족하는 구현체를 추가하고 `factory.py`에서 교체하는 것만으로 이루어진다 — 상위
로직(Skill·Agent)은 어떤 구현체가 쓰이는지 알 필요가 없다(QR-006 이식성).
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from src.models.cr import CRInfo, CRType
from src.models.resolution import CRResolution


class DoodreamConnector(ABC):
    """두드림(삼성중공업 요청관리 시스템) — CR 접수·과거 처리 이력 (PRD IR-001)."""

    @abstractmethod
    def get_cr(self, cr_id: str) -> CRInfo | None:
        """단일 CR 조회. 없으면 None."""

    @abstractmethod
    def search_cr_history(
        self, query: str, cr_type: CRType | None = None, top_k: int = 10
    ) -> list[CRInfo]:
        """과거 CR 이력 중 질의와 관련된 항목 검색 (유사 사례 검색의 원천 데이터)."""

    @abstractmethod
    def get_recent_crs(self, days: int, status: str | None = None) -> list[CRInfo]:
        """최근 N일 이내 접수된 CR 목록 (증분 인덱싱용, P2에서 사용)."""

    @abstractmethod
    def get_resolution(self, cr_id: str) -> CRResolution | None:
        """완료된 CR의 실제 영향 이력(Ground Truth) 조회. 없으면 None.

        두드림 자체에는 이 정보가 없다 — 실 연동 시 Git 커밋 이력에서 CR ID를 역추적해
        재구성한다(docs/DATA-GUIDE.md §5, docs/DATA-AI-STRATEGY.md 검토 1). P7 골든셋
        구성과 QR-001(누락률)·PR-002(Recall@5) 실측의 기준선이 된다.
        """


class GitHubConnector(ABC):
    """GitHub Enterprise — 코드베이스 검색 대상 (PRD IR-002)."""

    @abstractmethod
    def search_code(self, query: str, top_k: int = 10) -> list[dict[str, Any]]:
        """키워드로 코드 검색. 각 항목은 {file_path, content, repo} 형태."""

    @abstractmethod
    def list_files(self, path_prefix: str = "") -> list[str]:
        """전체 색인 대상 파일 목록 (P2 초기 인덱싱용)."""

    @abstractmethod
    def read_file(self, file_path: str) -> str:
        """파일 전체 내용 조회."""


class ConfluenceConnector(ABC):
    """Confluence — 개발/운영 문서·매뉴얼 (PRD IR-003)."""

    @abstractmethod
    def search_docs(self, query: str, space_key: str | None = None, top_k: int = 10) -> list[dict[str, Any]]:
        """키워드로 문서 검색. 각 항목은 {title, content, space_key} 형태."""

    @abstractmethod
    def list_pages(self, space_key: str | None = None) -> list[str]:
        """전체 색인 대상 문서 제목 목록 (P2 초기 인덱싱용)."""


class OracleConnector(ABC):
    """Oracle 19c 딕셔너리 — 테이블·컬럼·의존성 메타데이터, **읽기 전용** (PRD IR-004)."""

    @abstractmethod
    def get_dependencies(self, table_name: str) -> dict[str, list[str]]:
        """대상 테이블의 의존 관계. {"depends_on": [...], "referenced_by": [...], "programs": [...]}."""

    @abstractmethod
    def get_table_columns(self, table_name: str) -> list[dict[str, Any]]:
        """테이블 컬럼 목록. 각 항목은 {name, type, nullable}."""
