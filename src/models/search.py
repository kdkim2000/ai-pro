"""검색 결과 도메인 모델. P2(청킹·인덱싱)·P3(하이브리드 검색)가 채우는 값의 계약을 P1에서 먼저 고정한다."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

SourceType = Literal["github", "confluence", "cr_history"]


class SearchHit(BaseModel):
    """검색 파이프라인(BM25 → Dense → RRF → Rerank)의 단일 결과 항목.

    `metadata`는 청킹 단계(P2)가 채우는 출처 추적 정보(symbol·lineno·section 등, PRD DR-002)를
    그대로 담는다 — 근거 인용(SR-004)의 전제가 되므로 임의로 형태를 바꾸지 않는다.
    """

    doc_id: str
    source: SourceType
    chunk_type: str = Field(description="code_block · section · cr_record · fixed_size 등 (P2 청킹 산출)")
    text: str
    score: float = Field(description="융합/재정렬 이후의 최종 점수. 단계별 원점수는 metadata에 보존")
    rank: int = Field(ge=1)
    metadata: dict[str, Any] = Field(default_factory=dict)
