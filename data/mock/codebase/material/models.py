"""자재 도메인 모델. MATERIAL_MASTER · MATERIAL_STOCK 테이블에 대응."""

from dataclasses import dataclass


@dataclass
class Material:
    """MATERIAL_MASTER 테이블 매핑."""

    material_id: str
    material_name: str
    origin_code: str | None = None  # CR-2609-001에서 추가된 컬럼


@dataclass
class MaterialStock:
    """MATERIAL_STOCK 테이블 매핑."""

    material_id: str
    warehouse_code: str
    quantity: int
    safety_stock_qty: int = 0  # CR-2609-008에서 추가된 컬럼
