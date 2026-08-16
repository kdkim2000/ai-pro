"""Connector 팩토리. `USE_MOCK_CONNECTORS` 환경변수로 Mock/실 연동을 결정한다.

PoC 개발 환경은 사내 시스템에 접근할 수 없으므로(PRD CO-005), 실 연동 구현체는
아직 존재하지 않는다 — 이 팩토리가 유일한 교체 지점이며, 실 구현체가 추가되면
여기 딕셔너리 하나만 바뀐다(QR-006 이식성). 상위 코드(Skill·Agent)는 이 함수만 알면 된다.
"""

from __future__ import annotations

import os

from src.connectors.base import ConfluenceConnector, DoodreamConnector, GitHubConnector, OracleConnector

_CONNECTOR_NAMES = {"doodream", "github", "confluence", "oracle"}

ConnectorType = DoodreamConnector | GitHubConnector | ConfluenceConnector | OracleConnector


def _use_mock() -> bool:
    env_value = os.environ.get("USE_MOCK_CONNECTORS")
    if env_value is not None:
        return env_value.strip().lower() in ("1", "true", "yes")
    return True  # 기본값은 Mock — CO-005: PoC 개발 환경은 사내 시스템에 접근 불가


def get_connector(name: str) -> ConnectorType:
    if name not in _CONNECTOR_NAMES:
        raise ValueError(f"알 수 없는 커넥터: {name!r}. 사용 가능: {sorted(_CONNECTOR_NAMES)}")

    if _use_mock():
        from src.connectors.mock import (
            ConfluenceMockConnector,
            DoodreamMockConnector,
            GitHubMockConnector,
            OracleMockConnector,
        )

        mocks = {
            "doodream": DoodreamMockConnector,
            "github": GitHubMockConnector,
            "confluence": ConfluenceMockConnector,
            "oracle": OracleMockConnector,
        }
        return mocks[name]()

    raise NotImplementedError(
        f"'{name}' 커넥터의 실 연동 구현체가 아직 없습니다 (CO-005: 사내망 실측은 후속 단계). "
        "docs/DATA-GUIDE.md의 절차로 실데이터를 동일 형식으로 확보한 뒤 실 구현체를 추가하고 "
        "이 팩토리의 딕셔너리에 등록하세요."
    )
