"""Oracle 19c Mock Connector. data/mock/oracle_schema.json을 ALL_TAB_COLUMNS/ALL_DEPENDENCIES
조회 결과인 것처럼 서빙한다. 실제 연동 시 대체할 SQL은 docs/DATA-GUIDE.md에 명시되어 있다.
"""

from __future__ import annotations

import json
from typing import Any

from src.connectors.base import OracleConnector
from src.connectors.mock._paths import MOCK_DATA_DIR


class OracleMockConnector(OracleConnector):
    def __init__(self):
        path = MOCK_DATA_DIR / "oracle_schema.json"
        with open(path, "r", encoding="utf-8") as f:
            self._schema: dict[str, Any] = json.load(f)["tables"]

    def get_dependencies(self, table_name: str) -> dict[str, list[str]]:
        table = self._schema.get(table_name.upper())
        if table is None:
            return {"depends_on": [], "referenced_by": [], "programs": []}
        return {
            "depends_on": list(table["depends_on"]),
            "referenced_by": list(table["referenced_by"]),
            "programs": list(table["programs"]),
        }

    def get_table_columns(self, table_name: str) -> list[dict[str, Any]]:
        table = self._schema.get(table_name.upper())
        if table is None:
            return []
        return list(table["columns"])
