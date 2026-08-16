"""설비 가동률·점검 일정 서비스. EQUIPMENT_MASTER · EQUIPMENT_STATUS_LOG 테이블에 대응."""

from data.mock.codebase.common.db import get_connection


class EquipmentMonitor:
    """설비 가동률 계산 및 점검 일정 관리 (CR-2607-003·CR-2607-010·CR-2608-005의 근거 코드)."""

    def __init__(self):
        self.conn = get_connection()

    def get_uptime_ratio(self, equipment_id: str) -> float:
        """EQUIPMENT_MASTER, EQUIPMENT_STATUS_LOG를 조인하여 가동률 계산 (CR-2607-003 근거 코드)."""
        rows = self.conn.query(
            "SELECT status, duration_min FROM EQUIPMENT_STATUS_LOG "
            "JOIN EQUIPMENT_MASTER ON EQUIPMENT_STATUS_LOG.equipment_id = EQUIPMENT_MASTER.equipment_id "
            "WHERE EQUIPMENT_MASTER.equipment_id = :equipment_id",
            {"equipment_id": equipment_id},
        )
        total = sum(row["duration_min"] for row in rows)
        running = sum(row["duration_min"] for row in rows if row["status"] == "가동")
        return running / total if total else 0.0

    def check_alert_threshold(self, equipment_id: str, threshold: float) -> bool:
        """가동률이 임계값 이하인지 판정 (CR-2608-005: 임계값을 화면에서 설정 가능하게 변경된 로직)."""
        return self.get_uptime_ratio(equipment_id) <= threshold

    def get_maintenance_schedule(self, equipment_id: str) -> list[dict]:
        """점검 일정 조회 (CR-2607-010 근거 코드, CR-2608-011 반복 주기 설정 대상)."""
        return self.conn.query(
            "SELECT * FROM EQUIPMENT_MAINTENANCE WHERE equipment_id = :equipment_id",
            {"equipment_id": equipment_id},
        )

    def log_status_change_audit(self, equipment_id: str, old_status: str, new_status: str) -> None:
        """설비 상태 변경을 EQUIPMENT_AUDIT_LOG에 기록 (CR-2609-005 근거 코드).

        ⚠️ 의도적 픽스처(docs/DATA-AI-STRATEGY.md 검토 2): EQUIPMENT_AUDIT_LOG는 Oracle
        딕셔너리에 FK로 선언되어 있지 않다(oracle_ddl.sql 참조). 즉 `OracleConnector.
        get_dependencies("EQUIPMENT_MASTER")`만으로는 이 테이블이 영향받는다는 사실을
        알 수 없고, 이 함수처럼 코드를 직접 검색해야만 발견된다 — Skill 2가 "Oracle
        딕셔너리 + 코드베이스 조회"를 함께 쓰는 이유를 보여주는 실제 사례다.
        """
        self.conn.execute(
            "INSERT INTO EQUIPMENT_AUDIT_LOG (equipment_id, old_status, new_status) "
            "VALUES (:equipment_id, :old_status, :new_status)",
            {"equipment_id": equipment_id, "old_status": old_status, "new_status": new_status},
        )
