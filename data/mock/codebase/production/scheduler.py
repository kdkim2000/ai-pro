"""생산계획·작업지시 서비스. CR-2607-007(계획 대비 실적), CR-2607-004(작업지시서 조회)의 근거 코드."""

from data.mock.codebase.common.db import get_connection
from data.mock.codebase.production.models import ProductionSchedule, WorkOrder


class ProductionScheduler:
    """PRODUCTION_SCHEDULE, WORK_ORDER를 조회·비교하는 서비스."""

    def __init__(self):
        self.conn = get_connection()

    def get_schedule_by_process(self, process_code: str) -> list[ProductionSchedule]:
        """공정코드 기준 생산계획 조회 (CR-2608-001 검색조건 추가 대상)."""
        rows = self.conn.query(
            "SELECT schedule_id, process_code, planned_qty, actual_qty "
            "FROM PRODUCTION_SCHEDULE WHERE process_code = :process_code",
            {"process_code": process_code},
        )
        return [ProductionSchedule(**row) for row in rows]

    def compare_plan_vs_actual(self, process_code: str) -> float:
        """계획 대비 실적 달성률 계산 (CR-2607-007 근거 코드, CR-2608-008 소수점 표시 변경 대상)."""
        schedules = self.get_schedule_by_process(process_code)
        total_planned = sum(s.planned_qty for s in schedules)
        total_actual = sum(s.actual_qty for s in schedules)
        if total_planned == 0:
            return 0.0
        return total_actual / total_planned


class WorkOrderManager:
    """WORK_ORDER 조회 및 상태 관리 서비스."""

    def __init__(self):
        self.conn = get_connection()

    def list_orders_by_schedule(self, schedule_id: str) -> list[WorkOrder]:
        """공정별 작업지시서 목록 조회 (CR-2607-004 근거 코드)."""
        rows = self.conn.query(
            "SELECT order_id, schedule_id, status FROM WORK_ORDER WHERE schedule_id = :schedule_id",
            {"schedule_id": schedule_id},
        )
        return [WorkOrder(**row) for row in rows]

    def update_status(self, order_id: str, status: str) -> None:
        """작업지시 상태 변경 (CR-2609-003: '보류' 상태값 추가로 영향받는 코드)."""
        self.conn.execute(
            "UPDATE WORK_ORDER SET status = :status WHERE order_id = :order_id",
            {"order_id": order_id, "status": status},
        )
