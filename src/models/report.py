"""사전 분석 리포트 도메인 모델 (PRD FR-009). 요구사항 구체화·영향도 분석·검색 근거를 하나로 묶는다."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from src.models.gate import GateResult
from src.models.impact import ImpactResult
from src.models.search import SearchHit

HITLStatus = Literal["not_reached", "waiting", "approved", "rejected"]


class AnalysisReport(BaseModel):
    """사전 분석 리포트 초안. Skill 1(요구사항 구체화)·Skill 2(영향도 분석)의 산출을 합성한다."""

    cr_id: str
    structured_requirement: str = ""
    clarifying_questions: list[str] = Field(default_factory=list)
    impact: ImpactResult | None = None
    similar_cases: list[SearchHit] = Field(default_factory=list)
    gate_result: GateResult | None = None
    hitl_status: HITLStatus = "not_reached"
