"""자재 입출고·재고 조회 서비스. CR-2607-001(입출고 현황 조회), CR-2607-008(부족 알림)의 근거 코드."""

from data.mock.codebase.common.db import get_connection
from data.mock.codebase.material.models import Material, MaterialStock


class MaterialService:
    """MATERIAL_MASTER, MATERIAL_STOCK을 조회하는 서비스."""

    def __init__(self):
        self.conn = get_connection()

    def get_stock_by_warehouse(self, warehouse_code: str) -> list[MaterialStock]:
        """창고별 자재 재고 현황 조회 (CR-2607-001 근거 코드)."""
        rows = self.conn.query(
            "SELECT material_id, warehouse_code, quantity, safety_stock_qty "
            "FROM MATERIAL_STOCK WHERE warehouse_code = :warehouse_code",
            {"warehouse_code": warehouse_code},
        )
        return [MaterialStock(**row) for row in rows]

    def find_shortage_materials(self) -> list[MaterialStock]:
        """안전재고 이하로 떨어진 자재 목록 조회 (CR-2607-008 근거 코드)."""
        stocks = self.conn.query(
            "SELECT material_id, warehouse_code, quantity, safety_stock_qty "
            "FROM MATERIAL_STOCK WHERE quantity < safety_stock_qty"
        )
        return [MaterialStock(**row) for row in stocks]

    def get_material(self, material_id: str) -> Material | None:
        rows = self.conn.query(
            "SELECT material_id, material_name, origin_code FROM MATERIAL_MASTER WHERE material_id = :material_id",
            {"material_id": material_id},
        )
        return Material(**rows[0]) if rows else None
