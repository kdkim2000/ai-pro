"""Connector 계층 테스트. P1 DoD: 4개 커넥터 모두 목업 데이터를 조회하는 테스트 통과."""

from __future__ import annotations

import os

import pytest

os.environ.setdefault("USE_MOCK_CONNECTORS", "true")

from src.connectors import get_connector
from src.connectors.mock import (
    ConfluenceMockConnector,
    DoodreamMockConnector,
    GitHubMockConnector,
    OracleMockConnector,
)
from src.models.cr import CRType


class TestDoodreamMockConnector:
    """요청ID 형식은 `YYYYMM-N` + 5자리 시리얼이다(두드림 실제 스키마 확정, 2026-08-16).
    예: `202607-N00001`."""

    def setup_method(self):
        self.conn = DoodreamMockConnector()

    def test_get_cr_returns_known_record(self):
        cr = self.conn.get_cr("202607-N00001")
        assert cr is not None
        assert cr.cr_type == CRType.NEW_DEV
        assert "자재" in cr.title
        assert cr.system_name == "자재관리시스템"
        assert cr.screen_id == "MAT-1001"

    def test_get_cr_returns_none_for_unknown_id(self):
        assert self.conn.get_cr("209912-N99999") is None

    def test_search_cr_history_filters_by_type(self):
        results = self.conn.search_cr_history("컬럼 추가", cr_type=CRType.DB_CHANGE)
        assert len(results) > 0
        assert all(cr.cr_type == CRType.DB_CHANGE for cr in results)

    def test_search_cr_history_respects_top_k(self):
        results = self.conn.search_cr_history("화면", top_k=3)
        assert len(results) <= 3

    def test_loaded_at_least_30_records_across_3_types(self):
        # DR-004: CR 30건 이상, 3유형 혼합
        all_crs = self.conn.get_recent_crs(days=9999)
        assert len(all_crs) >= 30
        assert {cr.cr_type for cr in all_crs} == {CRType.NEW_DEV, CRType.FEATURE_CHANGE, CRType.DB_CHANGE}

    def test_get_recent_crs_sorts_by_received_at_descending(self):
        all_crs = self.conn.get_recent_crs(days=9999)
        received = [cr.received_at for cr in all_crs]
        assert received == sorted(received, reverse=True)

    def test_pending_cr_has_no_assignee_or_action_plan(self):
        pending = [cr for cr in self.conn.get_recent_crs(days=9999) if cr.status == "접수"]
        assert len(pending) > 0
        assert all(cr.assignee is None and cr.action_plan is None for cr in pending)

    def test_completed_cr_has_action_result_and_resolved_at(self):
        completed = [cr for cr in self.conn.get_recent_crs(days=9999) if cr.status == "완료"]
        assert len(completed) > 0
        assert all(cr.action_result is not None and cr.resolved_at is not None for cr in completed)

    def test_get_resolution_returns_ground_truth_for_completed_cr(self):
        # DR-007: 두드림에는 없는 "실제 영향" 정보 — CRResolution이 그 기준선
        resolution = self.conn.get_resolution("202607-N00001")
        assert resolution is not None
        assert "MATERIAL_MASTER" in resolution.actual_affected_tables
        assert "MaterialService" in resolution.actual_affected_programs

    def test_get_resolution_returns_none_for_unresolved_cr(self):
        assert self.conn.get_resolution("209912-N99999") is None

    def test_hidden_dependency_resolution_flags_the_near_miss(self):
        """202609-N00005: 사전 분석 단계 예상과 실제 영향이 달랐던 사례 (docs/DATA-AI-STRATEGY.md 검토 2)."""
        resolution = self.conn.get_resolution("202609-N00005")
        assert resolution is not None
        assert "EQUIPMENT_AUDIT_LOG" in resolution.actual_affected_tables


class TestGitHubMockConnector:
    """운영 코드베이스는 Java·PowerBuilder·C++Builder·.NET·ASP가 섞인 폴리글랏 저장소
    ~100개다(docs/DATA-AI-STRATEGY.md 검토 4·6). 여기서는 언어 스택별 대표 저장소
    6개를 표본으로 서빙한다. 이 커넥터는 사전 색인 대상이 아니라 GitHub MCP의 라이브
    조회(search_code 등)를 흉내낸다(ARCHITECTURE.md AD-019)."""

    def setup_method(self):
        self.conn = GitHubMockConnector()

    def test_search_code_finds_known_table_reference(self):
        hits = self.conn.search_code("MATERIAL_STOCK")
        assert len(hits) > 0
        assert any("material" in h["file_path"].lower() for h in hits)
        assert all("sha" in h for h in hits)

    def test_search_repositories_scopes_by_keyword(self):
        """AD-018 스코핑 우선: CR 단서로 100개 전체가 아니라 관련 저장소만 좁힌다."""
        repos = self.conn.search_repositories("EQUIPMENT_AUDIT_LOG")
        assert repos == ["repo-desktop-cpp"]

    def test_get_file_contents_directory_listing_spans_multiple_language_extensions(self):
        entries = self.conn.get_file_contents("repo-legacy-core")
        assert len(entries) >= 2
        assert all(e["path"].startswith("repo-legacy-core/") for e in entries)

    def test_get_file_contents_returns_file_content(self):
        entries = self.conn.get_file_contents("repo-legacy-core")
        first_path = entries[0]["path"].split("/", 1)[1]
        content = self.conn.get_file_contents("repo-legacy-core", path=first_path)
        assert isinstance(content, str)
        assert len(content) > 0

    def test_hidden_dependency_is_discoverable_via_code_search(self):
        """docs/DATA-AI-STRATEGY.md 검토 2·5: Oracle 딕셔너리로는 안 보이는
        EQUIPMENT_AUDIT_LOG 의존성이, 코드 검색으로는 실제로 발견된다는 것을 고정한다.
        이 픽스처는 C++ Builder(repo-desktop-cpp)에 있다 — 특정 언어의 우연이 아니라
        언어 무관하게 재현되는 성질임을 보이기 위함이다."""
        hits = self.conn.search_code("EQUIPMENT_AUDIT_LOG")
        assert len(hits) > 0
        assert any(h["repo"] == "repo-desktop-cpp" for h in hits)

    def test_undocumented_relationship_is_confirmed_by_code_usage(self):
        """PURCHASE_ORDER·WAREHOUSE_MASTER는 Oracle 딕셔너리에 문서화되어 있지 않지만
        (test_oracle 쪽 참조), 코드에는 실제 사용 증거가 있다 — 3신호 중 '코드 사용
        증거'가 채워지는 사례."""
        hits = self.conn.search_code("WAREHOUSE_MASTER")
        assert len(hits) > 0
        assert any(h["repo"] == "repo-legacy-core" for h in hits)

    def test_list_commits_filters_by_repo(self):
        commits = self.conn.list_commits("repo-legacy-core")
        assert len(commits) >= 1
        assert all("repo-legacy-core" in c["repos"] for c in commits)

    def test_get_commit_returns_none_when_repo_not_involved(self):
        assert self.conn.get_commit("repo-util-dotnet", "a1b2c3d") is None

    def test_get_commit_hidden_dependency_spans_two_repos(self):
        """CR-2609-005 Ground Truth: 사전 분석에서 예상 못한 EQUIPMENT_AUDIT_LOG
        영향이 커밋의 변경 파일 목록에서도 두 저장소에 걸쳐 확인된다."""
        commit = self.conn.get_commit("repo-desktop-cpp", "d0e1f2a")
        assert commit is not None
        assert set(commit["repos"]) == {"repo-client-pb", "repo-desktop-cpp"}


class TestConfluenceMockConnector:
    """실제 Confluence MCP 13개 tool 중 RAG 동기화(§4.1)에 쓰이는 4개만 반영한다.
    CQL은 사내 참조 가이드에서 관측된 사용 패턴의 부분집합을 지원한다."""

    def setup_method(self):
        self.conn = ConfluenceMockConnector()

    def test_search_content_filters_by_space(self):
        hits = self.conn.search_content("type = page AND space = 'PROD-DEV'")
        titles = {h["title"] for h in hits}
        assert "자재관리_화면_개발_가이드" in titles
        assert "인사_휴가_신청_매뉴얼" not in titles  # 다른 스페이스(HR-OPS)라 제외

    def test_search_content_filters_by_title_keyword(self):
        hits = self.conn.search_content("type = page AND title ~ '공정코드'")
        assert len(hits) > 0
        assert any("생산계획" in h["title"] for h in hits)

    def test_search_content_recent_changes_excludes_noise_docs(self):
        """§4.1 RAG 동기화 패턴: 최근 변경분만 동기화. 노이즈 문서(HR·재무)는
        last_modified가 오래되어 자연스럽게 제외된다(docs/DATA-AI-STRATEGY.md 검토 6)."""
        hits = self.conn.search_content(
            "type = page AND lastmodified > now('-30d') ORDER BY lastmodified DESC"
        )
        titles = [h["title"] for h in hits]
        assert "인사_휴가_신청_매뉴얼" not in titles
        assert "자재관리_화면_개발_가이드" in titles
        # ORDER BY lastmodified DESC 확인
        assert titles == sorted(
            titles, key=lambda t: self.conn._metadata[t]["last_modified"], reverse=True
        )

    def test_search_content_filters_by_label(self):
        hits = self.conn.search_content("label = quality")
        assert any(h["title"] == "품질검사_설비관리_운영_매뉴얼" for h in hits)

    def test_get_page_by_id_returns_full_content(self):
        page = self.conn.get_page_by_id("1001")
        assert page is not None
        assert page["title"] == "자재관리_화면_개발_가이드"
        assert "MATERIAL_MASTER" in page["body_html"]
        assert page["version"] == 3

    def test_get_page_by_id_unknown_returns_none(self):
        assert self.conn.get_page_by_id("9999") is None

    def test_get_space_info_all_lists_all_spaces_including_noise(self):
        """실제 getSpaceInfoAll처럼 사용자 권한과 무관하게 모든 스페이스를 반환한다."""
        spaces = {s["key"] for s in self.conn.get_space_info_all(limit=10)}
        assert {"PROD-DEV", "HR-OPS", "FIN-OPS"}.issubset(spaces)

    def test_get_child_returns_empty_for_flat_mock(self):
        assert self.conn.get_child("1001") == []


class TestOracleMockConnector:
    def setup_method(self):
        self.conn = OracleMockConnector()

    def test_get_dependencies_returns_expected_relations(self):
        deps = self.conn.get_dependencies("MATERIAL_MASTER")
        assert "MATERIAL_STOCK" in deps["referenced_by"]
        assert "BOM_ITEM" in deps["referenced_by"]
        assert "MaterialService" in deps["programs"]

    def test_get_dependencies_unknown_table_returns_empty(self):
        deps = self.conn.get_dependencies("NOT_A_TABLE")
        assert deps == {"depends_on": [], "referenced_by": [], "programs": []}

    def test_get_table_columns_returns_column_list(self):
        columns = self.conn.get_table_columns("MATERIAL_STOCK")
        column_names = {c["name"] for c in columns}
        assert "safety_stock_qty" in column_names

    def test_hidden_dependency_not_visible_via_oracle_dictionary_alone(self):
        """docs/DATA-AI-STRATEGY.md 검토 2: EQUIPMENT_AUDIT_LOG는 FK가 없어 딕셔너리
        조회만으로는 EQUIPMENT_MASTER의 의존 관계에 나타나지 않는다 — Skill 2가 Oracle
        딕셔너리 조회만으로는 불충분하고 코드베이스 검색을 병행해야 하는 근거."""
        deps = self.conn.get_dependencies("EQUIPMENT_MASTER")
        assert "EQUIPMENT_AUDIT_LOG" not in deps["referenced_by"]

        audit_log_deps = self.conn.get_dependencies("EQUIPMENT_AUDIT_LOG")
        assert audit_log_deps == {"depends_on": [], "referenced_by": [], "programs": []}

    def test_find_related_by_naming_narrow_pattern_is_precise(self):
        """docs/DATA-AI-STRATEGY.md 검토 5: 구체적인 명명 패턴(equipment_id)은 노이즈
        없이 정확히 관련 테이블만 찾는다."""
        matches = self.conn.find_related_by_naming("equipment_id")
        assert set(matches) == {
            "EQUIPMENT_MASTER",
            "EQUIPMENT_STATUS_LOG",
            "EQUIPMENT_MAINTENANCE",
            "EQUIPMENT_AUDIT_LOG",
        }
        assert "HR_ATTENDANCE_LOG" not in matches  # employee_id는 다른 패턴이므로 정확히 제외됨

    def test_find_related_by_naming_generic_pattern_is_noisy(self):
        """범용 컬럼명(status)은 재현율은 높지만 무관한 테이블도 함께 걸린다 — 명명
        규칙 단독으로는 정밀도가 낮다는 것을 고정한다."""
        matches = self.conn.find_related_by_naming("status")
        assert "EQUIPMENT_STATUS_LOG" in matches  # 진짜 정답
        assert "HR_ATTENDANCE_LOG" in matches  # 노이즈(거짓양성)
        assert "FINANCE_INVOICE" in matches  # 노이즈(거짓양성)
        assert len(matches) >= 5

    def test_find_related_by_naming_discovers_undocumented_relationship(self):
        """PURCHASE_ORDER·WAREHOUSE_MASTER는 get_dependencies()의 '문서화된' 관계에는
        없지만, 명명 규칙 검색으로는 발견된다 — 20,000테이블 규모에서 문서화가 불완전
        하다는 것의 축소판(docs/DATA-AI-STRATEGY.md 검토 5)."""
        documented = self.conn.get_dependencies("MATERIAL_MASTER")["referenced_by"]
        assert "PURCHASE_ORDER" not in documented

        naming_matches = self.conn.find_related_by_naming("material_id")
        assert "PURCHASE_ORDER" in naming_matches
        assert "MATERIAL_STOCK" in naming_matches  # 문서화도 되어 있고 명명으로도 찾아지는 경우

    def test_get_dependencies_stays_documented_only_scope(self):
        """get_dependencies()는 여전히 소수 도메인 테이블에 대해서만 '문서화된' 관계를
        반환한다 — 노이즈 테이블(HR/재무)까지 다루지 않는다."""
        deps = self.conn.get_dependencies("HR_EMPLOYEE")
        assert deps["referenced_by"] == ["HR_ATTENDANCE_LOG"]


class TestConnectorFactory:
    def test_factory_returns_mock_by_default(self, monkeypatch):
        monkeypatch.delenv("USE_MOCK_CONNECTORS", raising=False)
        conn = get_connector("doodream")
        assert isinstance(conn, DoodreamMockConnector)

    def test_factory_raises_for_unknown_connector(self):
        with pytest.raises(ValueError):
            get_connector("not_a_real_system")

    def test_factory_raises_not_implemented_when_real_requested(self, monkeypatch):
        monkeypatch.setenv("USE_MOCK_CONNECTORS", "false")
        with pytest.raises(NotImplementedError):
            get_connector("doodream")
