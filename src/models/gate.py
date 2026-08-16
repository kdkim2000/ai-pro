"""검증 게이트 결과 도메인 모델. 판정 로직 자체는 P6에서 구현하며, 여기서는 계약(스키마)만 고정한다.

게이트는 LLM을 호출하지 않는다(ARCHITECTURE.md AD-008). 이 모델에 LLM 관련 필드가
없다는 것 자체가 그 원칙의 증거다 — 신뢰도 점수·모델명 같은 필드를 넣고 싶어지면
그것은 게이트가 아니라 Skill의 책임이라는 신호다.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class GateRuleResult(BaseModel):
    """개별 확정 규칙(config/gate_rules.yaml)의 판정 결과."""

    rule_id: str
    passed: bool
    message: str = ""


class GateResult(BaseModel):
    """한 단계(step)에 대한 게이트 판정 결과."""

    step: str
    passed: bool
    failed_rules: list[GateRuleResult] = Field(default_factory=list)
    attempts: int = 1
