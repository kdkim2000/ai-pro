"""Oracle Mock Connector. data/mock/oracle_schema.json을 서빙한다.

실 운영 Oracle(ExaData, 약 2만 테이블)은 물리적 FK가 없다(docs/DATA-AI-STRATEGY.md
검토 5). `get_dependencies()`는 "문서화된(documented)" 관계만 반환하도록 설계했고
(대부분 비어있거나 불완전할 수 있음), `find_related_by_naming()`이 명명 규칙 기반
2차 신호를 제공한다. 실제 연동 시 대체할 API/MCP 설계는 docs/DATA-GUIDE.md에 명시.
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

    def find_related_by_naming(self, column_pattern: str) -> list[str]:
        pattern = column_pattern.lower()
        matches = [
            table_name
            for table_name, table in self._schema.items()
            if any(pattern in col["name"].lower() for col in table["columns"])
        ]
        return sorted(matches)
