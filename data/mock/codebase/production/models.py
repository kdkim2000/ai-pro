"""생산 도메인 모델. PRODUCTION_SCHEDULE · WORK_ORDER · BOM_ITEM 테이블에 대응."""

from dataclasses import dataclass, field


@dataclass
class ProductionSchedule:
    """PRODUCTION_SCHEDULE 테이블 매핑."""

    schedule_id: str
    process_code: str
    planned_qty: int
    actual_qty: int = 0


@dataclass
class WorkOrder:
    """WORK_ORDER 테이블 매핑."""

    order_id: str
    schedule_id: str
    status: str = "진행중"  # CR-2609-003에서 '보류' 상태값 추가


@dataclass
class BomItem:
    """BOM_ITEM 테이블 매핑. parent_item_id로 자기참조하는 트리 구조 (CR-2609-004 인덱스 대상)."""

    item_id: str
    parent_item_id: str | None
    material_id: str
    children: list["BomItem"] = field(default_factory=list)
