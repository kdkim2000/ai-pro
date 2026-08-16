"""도메인 모델 스키마 검증. 필드 존재·타입·기본값이 PRD·ARCHITECTURE.md 계약과 일치하는지 확인한다."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from src.models import (
    AnalysisReport,
    CRInfo,
    CRResolution,
    CRType,
    GateResult,
    ImpactCandidate,
    ImpactResult,
    SearchHit,
)


def _cr_kwargs(**overrides):
    base = dict(
        cr_id="202607-N00001",
        system_name="자재관리시스템",
        subsystem_name="자재입출고관리",
        screen_id="MAT-1001",
        screen_name="자재 입출고 현황 조회",
        title="자재 입출고 현황 조회 화면 신규 개발",
        description="자재 입출고 현황을 조회할 수 있는 화면이 필요함",
        cr_type=CRType.NEW_DEV,
        msp_registered_at="2026-07-01T08:30:00",
        requester="김철수",
        requester_dept="생산관리팀",
        requested_at="2026-07-01T09:15:00",
        received_at="2026-07-01T13:00:00",
    )
    base.update(overrides)
    return base


def test_cr_info_requires_core_fields():
    cr = CRInfo(**_cr_kwargs())
    assert cr.status == "접수"
    assert cr.assignee is None
    assert cr.action_plan is None
    assert cr.resolved_at is None
    assert cr.cr_type is CRType.NEW_DEV


def test_cr_info_rejects_unknown_cr_type():
    with pytest.raises(ValidationError):
        CRInfo(**_cr_kwargs(cr_id="202607-N00002", cr_type="invalid_type"))


def test_search_hit_rank_must_be_positive():
    with pytest.raises(ValidationError):
        SearchHit(doc_id="d1", source="github", chunk_type="code_block", text="x", score=0.9, rank=0)

    hit = SearchHit(doc_id="d1", source="github", chunk_type="code_block", text="x", score=0.9, rank=1)
    assert hit.metadata == {}


def test_impact_result_defaults_to_no_issues():
    impact = ImpactResult(cr_id="CR-0001")
    assert impact.affected_tables == []
    assert impact.oracle_consistency_issues == []
    assert impact.involves_db_change is False


def test_impact_candidate_requires_confidence_and_evidence_type():
    """docs/DATA-AI-STRATEGY.md 검토 5: 물리적 FK가 없으므로 영향도는 확률적 추론이다 —
    후보마다 신뢰도·근거유형이 있어야 한다."""
    candidate = ImpactCandidate(
        name="MATERIAL_MASTER", confidence=0.95, evidence_type="code_usage", evidence="MaterialServiceImpl.java에서 조회"
    )
    assert 0.0 <= candidate.confidence <= 1.0

    with pytest.raises(ValidationError):
        ImpactCandidate(name="X", confidence=1.5, evidence_type="code_usage")  # 범위 초과

    with pytest.raises(ValidationError):
        ImpactCandidate(name="X", confidence=0.5, evidence_type="not_a_valid_type")


def test_impact_result_holds_candidates_not_bare_strings():
    impact = ImpactResult(
        cr_id="CR-0001",
        affected_tables=[
            ImpactCandidate(name="MATERIAL_MASTER", confidence=1.0, evidence_type="documented"),
            ImpactCandidate(name="PURCHASE_ORDER", confidence=0.4, evidence_type="naming_convention"),
        ],
    )
    assert impact.affected_tables[0].name == "MATERIAL_MASTER"
    assert impact.affected_tables[1].confidence == 0.4


def test_gate_result_no_llm_related_fields():
    """게이트는 LLM을 호출하지 않는다(ARCHITECTURE.md AD-008) — 모델에 신뢰도·모델명 필드가 없어야 한다."""
    result = GateResult(step="requirement", passed=True)
    forbidden_fields = {"confidence", "model", "llm_provider"}
    assert forbidden_fields.isdisjoint(GateResult.model_fields.keys())
    assert result.attempts == 1


def test_analysis_report_composes_nested_models():
    report = AnalysisReport(
        cr_id="CR-0001",
        impact=ImpactResult(
            cr_id="CR-0001",
            affected_tables=[ImpactCandidate(name="MATERIAL_MASTER", confidence=1.0, evidence_type="documented")],
        ),
        similar_cases=[SearchHit(doc_id="d1", source="cr_history", chunk_type="cr_record", text="x", score=0.8, rank=1)],
    )
    assert report.hitl_status == "not_reached"
    assert report.impact.affected_tables[0].name == "MATERIAL_MASTER"
    assert len(report.similar_cases) == 1


def test_cr_resolution_defaults_are_empty():
    """DR-007: 두드림에는 없는 Ground Truth 모델. 필드가 없으면 빈 리스트/문자열로 시작한다."""
    resolution = CRResolution(cr_id="CR-0001")
    assert resolution.actual_affected_tables == []
    assert resolution.actual_affected_programs == []
    assert resolution.commit_refs == []
    assert resolution.notes == ""


def test_cr_resolution_captures_ground_truth():
    resolution = CRResolution(
        cr_id="202609-N00005",
        actual_affected_tables=["EQUIPMENT_STATUS_LOG", "EQUIPMENT_AUDIT_LOG"],
        actual_affected_programs=["EquipmentMonitor"],
        commit_refs=["d0e1f2a"],
        notes="숨은 의존성 발견 사례",
    )
    assert "EQUIPMENT_AUDIT_LOG" in resolution.actual_affected_tables
