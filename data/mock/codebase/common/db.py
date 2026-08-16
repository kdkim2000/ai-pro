"""공통 DB 접근 유틸리티. 각 도메인 서비스가 공유하는 저수준 함수."""


class DBConnection:
    """Oracle 19c 커넥션 래퍼 (목업 — 실제 접속 없음)."""

    def __init__(self, dsn: str):
        self.dsn = dsn

    def query(self, sql: str, params: dict | None = None) -> list[dict]:
        raise NotImplementedError("목업 코드베이스 — 실제 실행 대상 아님")

    def execute(self, sql: str, params: dict | None = None) -> int:
        raise NotImplementedError("목업 코드베이스 — 실제 실행 대상 아님")


def get_connection() -> DBConnection:
    return DBConnection(dsn="oracle19c://prod-db")
