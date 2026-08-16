"""BOM(자재명세서) 트리 조회 서비스. CR-2607-006(BOM 트리 조회), CR-2609-004(자기참조 인덱스)의 근거 코드."""

from data.mock.codebase.common.db import get_connection
from data.mock.codebase.production.models import BomItem


class BomService:
    """BOM_ITEM의 자기참조 구조(parent_item_id)를 재귀 조회하는 서비스."""

    def __init__(self):
        self.conn = get_connection()

    def get_children(self, parent_item_id: str | None) -> list[BomItem]:
        rows = self.conn.query(
            "SELECT item_id, parent_item_id, material_id FROM BOM_ITEM WHERE parent_item_id = :parent_item_id",
            {"parent_item_id": parent_item_id},
        )
        return [BomItem(**row) for row in rows]

    def build_tree(self, root_item_id: str) -> BomItem:
        """루트 item_id로부터 전체 BOM 트리를 재귀 구성 (CR-2608-006 전체 펼치기 대상 로직)."""
        rows = self.conn.query(
            "SELECT item_id, parent_item_id, material_id FROM BOM_ITEM WHERE item_id = :item_id",
            {"item_id": root_item_id},
        )
        root = BomItem(**rows[0])
        root.children = [self._build_subtree(child) for child in self.get_children(root.item_id)]
        return root

    def _build_subtree(self, node: BomItem) -> BomItem:
        node.children = [self._build_subtree(child) for child in self.get_children(node.item_id)]
        return node
