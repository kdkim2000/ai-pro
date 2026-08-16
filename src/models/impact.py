"""영향도 분석 결과 도메인 모델 (PRD FR-008 출력, IR-004 Oracle 간접 연동 결과).

**2차 데이터·AI 전략 재검토(`docs/DATA-AI-STRATEGY.md` 검토 5) 이후 재설계됨.** 운영
Oracle(ExaData, 약 2만 테이블)은 물리적 FK를 쓰지 않는다 — "정답 그래프를 조회"하는
모델은 성립하지 않는다. 영향도는 문서화된 관계·명명 규칙·코드 사용 증거 세 신호를
LLM이 종합한 **확률적 추론**의 결과이며, 반드시 신뢰도(confidence)와 근거(evidence)를
동반해야 한다. 이 점에서 `CRResolution`(실측 후 확정된 사실, `list[str]`)과 다르다 —
`ImpactResult`는 예측(불확실), `CRResolution`은 정답(확정)이다.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

EvidenceType = Literal["documented", "naming_convention", "code_usage", "llm_inference"]


class ImpactCandidate(BaseModel):
    """영향 후보(테이블 또는 프로그램) 하나와 그 근거.

    `evidence_type`은 어떤 신호로 이 후보를 찾았는지를 명시한다(`docs/ARCHITECTURE.md`
    AD-015의 세 신호 + LLM 종합). `documented`가 가장 신뢰도가 높지만 실제로는 가장
    드물고, `naming_convention`은 재현율은 높지만 정밀도가 낮다(노이즈 유발) — 이
    필드가 있어야 Skill 2가 "왜 이 테이블을 후보로 올렸는지"를 리포트에서 설명할 수 있다.
    """

    name: str
    confidence: float = Field(ge=0.0, le=1.0)
    evidence_type: EvidenceType
    evidence: str = ""


class ImpactResult(BaseModel):
    """문서화된 관계·명명 규칙·코드 사용 증거를 종합한 영향도 분석 결과."""

    cr_id: str
    affected_tables: list[ImpactCandidate] = Field(default_factory=list)
    affected_programs: list[ImpactCandidate] = Field(default_factory=list)
    oracle_consistency_issues: list[str] = Field(
        default_factory=list, description="정합성 문제 목록. 빈 리스트면 이상 없음(게이트 IMP-004 판정 대상)"
    )
    involves_db_change: bool = False
    evidence: list[str] = Field(default_factory=list)
