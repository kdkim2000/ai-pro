"""CR(Change Request) 도메인 모델.

필드는 두드림의 실제 스키마를 반영한다(사용자 확정, 2026-08-16) — 요청ID·시스템·
서브시스템·화면ID·화면명·요청제목·요청내용·조치계획·조치결과·요청상태·요청유형·
MSP등록일시·신청자·신청부서·요청일시·접수일시·담당자·PI담당자·CI담당자·조치완료일시
20개 필드. 상류 저장소(kdkim2000/ai-pro-agent) T2-1의 교훈 — collector.py가
`affected_systems`·`tags`·`actual_hours`·`estimated_hours`를 임의로 상정했다가
"두드림이 관리하지 않는 필드"였음이 드러난 사례 — 를 반복하지 않기 위해, 검증되지
않은 필드는 추가하지 않는다.
"""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field


class CRType(str, Enum):
    """CR 유형(요청유형) 3분류. ARCHITECTURE.md AD-001의 조건 분기 기준과 동일."""

    NEW_DEV = "new_dev"
    FEATURE_CHANGE = "feature_change"
    DB_CHANGE = "db_change"


class CRInfo(BaseModel):
    """두드림에서 접수되는 CR 원본 정보 (PRD FR-001 출력).

    괄호는 두드림 원본 필드명(한글). 순서는 원본 필드 순서와 동일하게 맞췄다
    (`docs/DATA-GUIDE.md` §1 필드 매핑표 참조).
    """

    cr_id: str = Field(description="요청ID. 형식: YYYYMM-N + 5자리 시리얼, 예: 202607-N00001")
    system_name: str = Field(description="시스템")
    subsystem_name: str = Field(description="서브시스템")
    screen_id: str = Field(description="화면ID")
    screen_name: str = Field(description="화면명")
    title: str = Field(description="요청제목")
    description: str = Field(description="요청내용")
    action_plan: str | None = Field(default=None, description="조치계획 — 접수 상태에서는 아직 없음")
    action_result: str | None = Field(default=None, description="조치결과 — 완료 상태에서만 채워짐")
    status: str = Field(default="접수", description="요청상태 — 접수/진행중/완료")
    cr_type: CRType = Field(description="요청유형")
    msp_registered_at: str = Field(description="MSP등록일시, ISO 8601")
    requester: str = Field(description="신청자")
    requester_dept: str = Field(description="신청부서")
    requested_at: str = Field(description="요청일시, ISO 8601")
    received_at: str = Field(description="접수일시, ISO 8601 — get_recent_crs의 정렬 기준")
    assignee: str | None = Field(default=None, description="담당자 — 접수 상태에서는 아직 없음")
    pi_assignee: str | None = Field(default=None, description="PI담당자")
    ci_assignee: str | None = Field(default=None, description="CI담당자")
    resolved_at: str | None = Field(default=None, description="조치완료일시, ISO 8601 — 완료 상태에서만 채워짐")
