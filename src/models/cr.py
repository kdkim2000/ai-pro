"""CR(Change Request) 도메인 모델.

필드는 두드림의 실제 스키마만 반영한다. 상류 저장소(kdkim2000/ai-pro-agent) T2-1의
교훈 — collector.py가 `affected_systems`·`tags`·`actual_hours`·`estimated_hours`를
임의로 상정했다가 "두드림이 관리하지 않는 필드"였음이 드러난 사례 — 를 반복하지 않기 위해,
검증되지 않은 필드는 추가하지 않는다. 실데이터 연동 시 필드가 확인되면 그때 확장한다.
"""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field


class CRType(str, Enum):
    """CR 유형 3분류. ARCHITECTURE.md AD-001의 조건 분기 기준과 동일."""

    NEW_DEV = "new_dev"
    FEATURE_CHANGE = "feature_change"
    DB_CHANGE = "db_change"


class CRInfo(BaseModel):
    """두드림에서 접수되는 CR 원본 정보 (PRD FR-001 출력)."""

    cr_id: str
    title: str
    description: str
    cr_type: CRType
    status: str = Field(default="접수", description="두드림 처리 상태")
    requester: str
    assignee: str | None = None
    created_at: str = Field(description="ISO 8601 날짜 문자열, 예: 2026-07-01")
