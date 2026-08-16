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
    """GitHub Enterprise — 실제로는 REST+PAT가 아니라 **GitHub MCP**(`mcp__github__`
    접두사, 약 77개 tool)로 접근한다(PRD IR-002, 사내 참조 가이드 "GitHub MCP Tools —
    AI 활용 가이드" 2026-08-16 확인). 사내 GitHub(`code.sdsdev.co.kr`)는
    `owner="shici"`로 접근한다(참조 가이드 §12.4).

    **ARCHITECTURE.md AD-019**: 100개 저장소·약 2만 화면 규모를 사전 색인(배치
    임베딩)하지 않는다 — `search_code`가 GitHub 자체의 라이브 전체 검색이므로, 여기서
    받은 후보 집합에 한해서만 자체 구현 BM25·Dense·RRF·Reranker(C6~C8)를 재적용하는
    2단계 파이프라인으로 검색을 구성한다. 이 인터페이스의 5개 메서드는 그 파이프라인이
    실제로 쓰는 MCP tool만 반영한다(전체 77개 중 5개).

    이 계약의 `repo` 파라미터는 편의상 "owner/repo"를 하나의 문자열로 취급한다 — 실
    연동 시 실제 MCP tool 호출부에서 `owner`/`repo`로 분리한다(Connector가 이 차이를
    숨기는 지점, 원칙 P5).
    """

    @abstractmethod
    def search_code(self, query: str, per_page: int = 30) -> list[dict[str, Any]]:
        """GitHub 전체 코드 검색. `mcp__github__search_code`에 대응. GitHub 검색
        구문을 지원한다(예: `"content:MATERIAL_STOCK language:Java"`). 각 항목은
        {file_path, content, repo, sha} 형태 — 사전 색인이 아니라 매 호출이 라이브
        조회다. 이 결과는 최종 응답이 아니라 자체 재순위화 파이프라인의 1단계
        후보(recall)로만 쓰인다."""

    @abstractmethod
    def get_file_contents(
        self, repo: str, path: str | None = None, ref: str | None = None
    ) -> str | list[dict[str, Any]]:
        """파일 또는 디렉터리 내용 조회. `mcp__github__get_file_contents`에 대응.
        `path`가 파일이면 내용 문자열, 디렉터리(또는 생략 시 저장소 루트)면 항목
        목록을 반환한다. 최종 리포트에 포함될 파일의 전체 맥락을 가져오는 용도로
        쓰인다."""

    @abstractmethod
    def search_repositories(self, query: str) -> list[str]:
        """저장소 검색. `mcp__github__search_repositories`에 대응. CR 단서로 관련
        저장소를 3~10개로 좁히는 스코핑 1단계에 쓰인다(AD-018 스코핑 우선) —
        100개 전체를 매 CR마다 훑지 않기 위한 진입점."""

    @abstractmethod
    def list_commits(
        self, repo: str, author: str | None = None, per_page: int = 30
    ) -> list[dict[str, Any]]:
        """커밋 이력 조회. `mcp__github__list_commits`에 대응. 두드림이 관리하지
        않는 "CR이 실제로 무엇에 영향을 미쳤는가"(Ground Truth)를 커밋 이력에서
        역추적하는 데 쓰인다(docs/DATA-GUIDE.md §5)."""

    @abstractmethod
    def get_commit(self, repo: str, sha: str) -> dict[str, Any] | None:
        """특정 커밋 상세(변경 파일 목록 포함) 조회. `mcp__github__get_commit`에
        대응. 없으면 None."""


class ConfluenceConnector(ABC):
    """Confluence — 실제로는 REST API가 아니라 **Confluence MCP**(`mcp__confluence-mcp__`
    접두사, 13개 tool)로만 접근한다("MCP 전용: 직접 REST API 호출 금지" — 사내 참조
    가이드 §5). 본 인터페이스는 그 13개 중 **RAG 동기화에 실제로 쓰이는 4개**만 반영한다
    (사내 가이드 §4.1 "RAG 동기화" 패턴과 1:1 대응, PRD IR-003).

    실 구현체는 REST 클라이언트가 아니라 **MCP 클라이언트**(stdio/SSE로 confluence-mcp
    서버를 호출)가 된다 — Connector 추상화가 "REST냐 MCP냐"까지 숨기는 지점이다
    (원칙 P5). Rate limit(동시 5개 권장, 429 시 backoff)은 실 구현체의 책임이다.
    """

    @abstractmethod
    def search_content(self, cql: str, limit: int = 25, start: int = 0) -> list[dict[str, Any]]:
        """CQL(Confluence Query Language) 검색. `mcp__confluence-mcp__searchContent`에
        대응. 예: `"space = 'PROD-DEV' AND lastmodified > now('-30d')"`.
        각 항목은 {id, title, space_key, last_modified} 형태(본문 미포함 — get_page_by_id로 별도 조회)."""

    @abstractmethod
    def get_page_by_id(
        self, page_id: str, expand: str = "body.storage,history,space,version"
    ) -> dict[str, Any] | None:
        """단일 페이지 조회. `mcp__confluence-mcp__getPageByID`에 대응. 응답에
        {id, title, space_key, version, body_html, created_by, created_date} 포함."""

    @abstractmethod
    def get_child(self, page_id: str, limit: int = 25, start: int = 0) -> list[dict[str, Any]]:
        """하위 페이지 목록. `mcp__confluence-mcp__getChild`에 대응. 트리 구조 탐색용."""

    @abstractmethod
    def get_space_info_all(self, limit: int = 10, start: int = 0) -> list[dict[str, Any]]:
        """전체 스페이스 목록. `mcp__confluence-mcp__getSpaceInfoAll`에 대응.
        RAG 동기화 1단계(동기화 대상 스페이스 확인)에서 사용."""


class OracleConnector(ABC):
    """Oracle 메타데이터 — ExaData 통합 DB(약 2만 테이블)에 **간접 API/MCP로만** 접근
    가능하고(직접 접속 불가), **물리적 FK를 쓰지 않는다** (PRD IR-004, CO-010).

    이 제약 때문에 `get_dependencies()`만으로는 실제 관계 대부분을 알 수 없다
    (docs/DATA-AI-STRATEGY.md 검토 5). `find_related_by_naming()`이 재현율은 높지만
    정밀도가 낮은 2차 신호를 제공하고, 최종 판단은 Skill 2가 코드 사용 증거·LLM 종합과
    함께 신뢰도를 매겨 내린다 — 이 커넥터는 확정 답을 주지 않는다.
    """

    @abstractmethod
    def get_dependencies(self, table_name: str) -> dict[str, list[str]]:
        """**문서화된(documented)** 관계만 반환한다 — 물리적 FK 조회가 아니다.
        {"depends_on": [...], "referenced_by": [...], "programs": [...]}.
        대부분의 실제 관계는 문서화되어 있지 않으므로 빈 배열이 나올 수 있다."""

    @abstractmethod
    def get_table_columns(self, table_name: str) -> list[dict[str, Any]]:
        """테이블 컬럼 목록. 각 항목은 {name, type, nullable}."""

    @abstractmethod
    def find_related_by_naming(self, column_pattern: str) -> list[str]:
        """컬럼명에 `column_pattern`을 포함하는 모든 테이블을 찾는다 — 명명 규칙 기반
        2차 신호. 재현율은 높지만 범용 컬럼명(예: `status`)에서는 정밀도가 낮다."""
