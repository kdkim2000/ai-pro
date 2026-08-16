"""두드림 Mock Connector. data/mock/cr_history.json을 읽어 서빙한다.

검색은 P3에서 구현할 BM25/Dense가 아니라 단순 부분 문자열 매칭이다 — 이 계층의
책임은 "실제 시스템과 동일한 모양의 데이터를 반환하는 것"이지 검색 품질이 아니다.
"""

from __future__ import annotations

import json

from src.connectors.base import DoodreamConnector
from src.connectors.mock._paths import MOCK_DATA_DIR
from src.models.cr import CRInfo, CRType
from src.models.resolution import CRResolution


class DoodreamMockConnector(DoodreamConnector):
    def __init__(self):
        path = MOCK_DATA_DIR / "cr_history.json"
        with open(path, "r", encoding="utf-8") as f:
            raw = json.load(f)
        self._crs: list[CRInfo] = [CRInfo(**item) for item in raw]
        self._by_id: dict[str, CRInfo] = {cr.cr_id: cr for cr in self._crs}

        resolutions_path = MOCK_DATA_DIR / "cr_resolutions.json"
        with open(resolutions_path, "r", encoding="utf-8") as f:
            resolutions_raw = json.load(f)
        self._resolutions: dict[str, CRResolution] = {
            item["cr_id"]: CRResolution(**item) for item in resolutions_raw
        }

    def get_cr(self, cr_id: str) -> CRInfo | None:
        return self._by_id.get(cr_id)

    def search_cr_history(
        self, query: str, cr_type: CRType | None = None, top_k: int = 10
    ) -> list[CRInfo]:
        query_lower = query.lower()
        candidates = [
            cr
            for cr in self._crs
            if (cr_type is None or cr.cr_type == cr_type)
            and (query_lower in cr.title.lower() or query_lower in cr.description.lower())
        ]
        return candidates[:top_k]

    def get_recent_crs(self, days: int, status: str | None = None) -> list[CRInfo]:
        # 목업 데이터는 고정 날짜라 "최근 N일"을 실제 현재 시각 기준으로 계산하지 않는다.
        # 대신 전체 이력을 최신순(접수일시=received_at 내림차순)으로 정렬해 상위 항목을
        # 반환한다 — 실제 연동 시에는 두드림 API의 날짜 필터를 그대로 사용한다
        # (docs/DATA-GUIDE.md 참조).
        candidates = [cr for cr in self._crs if status is None or cr.status == status]
        return sorted(candidates, key=lambda cr: cr.received_at, reverse=True)

    def get_resolution(self, cr_id: str) -> CRResolution | None:
        return self._resolutions.get(cr_id)
