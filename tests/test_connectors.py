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
