"""영향도 분석 결과 도메인 모델 (PRD FR-008 출력, IR-004 Oracle 딕셔너리 연동 결과)."""

from __future__ import annotations

from pydantic import BaseModel, Field


class ImpactResult(BaseModel):
    """Oracle 딕셔너리 의존성 + 코드베이스 조회 결과.

    `evidence`는 어떤 근거(딕셔너리 뷰 조회 결과·코드 검색 결과)로 이 결론에 도달했는지를
    사람이 읽을 수 있는 문장으로 남긴다 — SR-004(판단 근거 인용)의 구체적 구현체.
    """

    cr_id: str
    affected_tables: list[str] = Field(default_factory=list)
    affected_programs: list[str] = Field(default_factory=list)
    oracle_consistency_issues: list[str] = Field(
        default_factory=list, description="정합성 문제 목록. 빈 리스트면 이상 없음(게이트 IMP-004 판정 대상)"
    )
    involves_db_change: bool = False
    evidence: list[str] = Field(default_factory=list)
