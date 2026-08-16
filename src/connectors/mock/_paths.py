"""Mock 데이터 위치. 모든 mock 커넥터가 공유한다."""

from pathlib import Path

MOCK_DATA_DIR = Path(__file__).resolve().parents[3] / "data" / "mock"
