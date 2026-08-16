"""품질검사 이력·통계 서비스. QUALITY_INSPECTION 테이블에 대응. CR-2607-002·CR-2607-009·CR-2609-002의 근거 코드."""

from collections import Counter

from data.mock.codebase.common.db import get_connection


class QualityInspectionService:
    """QUALITY_INSPECTION 조회 및 defect_type별 통계 서비스."""

    def __init__(self):
        self.conn = get_connection()

    def get_recent_inspections(self, months: int = 6) -> list[dict]:
        """최근 N개월 검사 이력 조회 (CR-2607-002 근거 코드, CR-2608-004 기간 필터 변경 대상)."""
        return self.conn.query(
            "SELECT * FROM QUALITY_INSPECTION WHERE inspection_date >= ADD_MONTHS(SYSDATE, :neg_months)",
            {"neg_months": -months},
        )

    def defect_type_statistics(self) -> Counter:
        """defect_type별 발생 빈도 통계 (CR-2607-009 근거 코드).

        주의: defect_type이 현재 자유 텍스트 컬럼이라 통계 집계 시 표기 편차가 발생할 수 있음
        (CR-2609-009에서 표준 코드값으로 전환 예정 — 전환 전까지는 이 함수의 결과가 부정확할 수 있음).
        """
        rows = self.conn.query("SELECT defect_type FROM QUALITY_INSPECTION")
        return Counter(row["defect_type"] for row in rows)
