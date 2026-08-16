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
    def setup_method(self):
        self.conn = DoodreamMockConnector()

    def test_get_cr_returns_known_record(self):
        cr = self.conn.get_cr("CR-2607-001")
        assert cr is not None
        assert cr.cr_type == CRType.NEW_DEV
        assert "자재" in cr.title

    def test_get_cr_returns_none_for_unknown_id(self):
        assert self.conn.get_cr("CR-9999-999") is None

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

    def test_get_resolution_returns_ground_truth_for_completed_cr(self):
        # DR-007: 두드림에는 없는 "실제 영향" 정보 — CRResolution이 그 기준선
        resolution = self.conn.get_resolution("CR-2607-001")
        assert resolution is not None
        assert "MATERIAL_MASTER" in resolution.actual_affected_tables
        assert "MaterialService" in resolution.actual_affected_programs

    def test_get_resolution_returns_none_for_unresolved_cr(self):
        assert self.conn.get_resolution("CR-9999-999") is None

    def test_hidden_dependency_resolution_flags_the_near_miss(self):
        """CR-2609-005: 사전 분석 단계 예상과 실제 영향이 달랐던 사례 (docs/DATA-AI-STRATEGY.md 검토 2)."""
        resolution = self.conn.get_resolution("CR-2609-005")
        assert resolution is not None
        assert "EQUIPMENT_AUDIT_LOG" in resolution.actual_affected_tables


class TestGitHubMockConnector:
    def setup_method(self):
        self.conn = GitHubMockConnector()

    def test_search_code_finds_known_table_reference(self):
        hits = self.conn.search_code("MATERIAL_STOCK")
        assert len(hits) > 0
        assert any("material" in h["file_path"] for h in hits)

    def test_list_files_returns_python_sources(self):
        files = self.conn.list_files()
        assert len(files) >= 5
        assert all(f.endswith(".py") for f in files)

    def test_read_file_returns_content(self):
        files = self.conn.list_files()
        content = self.conn.read_file(files[0])
        assert len(content) > 0

    def test_hidden_dependency_is_discoverable_via_code_search(self):
        """docs/DATA-AI-STRATEGY.md 검토 2: Oracle 딕셔너리로는 안 보이는 EQUIPMENT_AUDIT_LOG
        의존성이, 코드 검색으로는 실제로 발견된다는 것을 고정한다."""
        hits = self.conn.search_code("EQUIPMENT_AUDIT_LOG")
        assert len(hits) > 0
        assert any("equipment" in h["file_path"] for h in hits)


class TestConfluenceMockConnector:
    def setup_method(self):
        self.conn = ConfluenceMockConnector()

    def test_search_docs_finds_known_keyword(self):
        hits = self.conn.search_docs("공정코드")
        assert len(hits) > 0

    def test_list_pages_returns_markdown_titles(self):
        pages = self.conn.list_pages()
        assert len(pages) >= 3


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
