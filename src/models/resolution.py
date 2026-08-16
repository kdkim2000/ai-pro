"""CR 실제 영향 이력(Ground Truth) 도메인 모델.

`CRInfo`(요청 시점 정보)와 구분되는 "완료 후 실제로 무엇이 바뀌었는가"를 담는다.
두드림은 이 정보를 관리하지 않는다(docs/DATA-AI-STRATEGY.md 검토 1) — 실데이터
전환 시 이 필드들은 Git 커밋 이력에서 CR ID를 역추적해 재구성해야 한다
(docs/DATA-GUIDE.md §5 참조). 이 모델이 없으면 PRD QR-001(누락률)·PR-002(Recall@5)를
측정할 기준선(ground truth) 자체가 없다.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class CRResolution(BaseModel):
    """완료된 CR의 실제 영향 이력."""

    cr_id: str
    actual_affected_tables: list[str] = Field(default_factory=list)
    actual_affected_programs: list[str] = Field(default_factory=list)
    commit_refs: list[str] = Field(default_factory=list, description="실제로는 Git 커밋 해시/PR 번호")
    notes: str = ""
