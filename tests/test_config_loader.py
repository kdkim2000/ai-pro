"""설정 로더 테스트.

P0의 DoD는 "config.yaml 값을 바꾸면 코드 동작이 실제로 바뀌는 것"이다.
test_config_change_affects_computed_behavior가 그 증거다 — 단순히 값을 다시 읽는지가
아니라, 그 값을 사용하는 계산 결과가 실제로 달라지는지를 검증한다.
"""

from __future__ import annotations

import time

import pytest

from src.config.loader import ConfigLoader, get_config, reset_config

CONFIG_YAML = """
rag:
  bm25_weight: 0.3
  dense_weight: 0.7
llm:
  provider: mock
  endpoint: "${TEST_ENDPOINT}"
  fallback: "${TEST_MISSING:-default-value}"
"""


@pytest.fixture
def config_file(tmp_path):
    path = tmp_path / "config.yaml"
    path.write_text(CONFIG_YAML, encoding="utf-8")
    return path


def test_get_dotted_key_reads_yaml_value(config_file):
    loader = ConfigLoader(config_file, env_path=None)
    assert loader.get("rag.bm25_weight") == 0.3
    assert loader.get("rag.dense_weight") == 0.7


def test_missing_key_returns_default(config_file):
    loader = ConfigLoader(config_file, env_path=None)
    assert loader.get("rag.nonexistent", "fallback") == "fallback"
    assert loader.get("does.not.exist") is None


def test_env_var_substitution(config_file, monkeypatch):
    monkeypatch.setenv("TEST_ENDPOINT", "https://example.internal")
    loader = ConfigLoader(config_file, env_path=None)
    assert loader.get("llm.endpoint") == "https://example.internal"


def test_env_var_default_when_unset(config_file, monkeypatch):
    monkeypatch.delenv("TEST_MISSING", raising=False)
    loader = ConfigLoader(config_file, env_path=None)
    assert loader.get("llm.fallback") == "default-value"


def test_hot_reload_reflects_file_change(config_file):
    loader = ConfigLoader(config_file, env_path=None)
    assert loader.get("rag.bm25_weight") == 0.3

    time.sleep(0.01)  # 파일시스템 mtime 해상도 확보
    config_file.write_text(
        CONFIG_YAML.replace("bm25_weight: 0.3", "bm25_weight: 0.5"), encoding="utf-8"
    )

    assert loader.get("rag.bm25_weight") == 0.5


def test_config_change_affects_computed_behavior(config_file):
    """DoD: config.yaml 값을 바꾸면 코드 동작이 실제로 바뀐다."""
    loader = ConfigLoader(config_file, env_path=None)

    def weighted_score(bm25_score: float, dense_score: float) -> float:
        w_bm25 = loader.get("rag.bm25_weight")
        w_dense = loader.get("rag.dense_weight")
        return w_bm25 * bm25_score + w_dense * dense_score

    # bm25_score와 dense_score를 다르게 두어야 가중치 변화가 결과에 드러난다
    # (둘 다 1.0이면 w_bm25+w_dense가 항상 1.0으로 상쇄되어 무엇을 바꿔도 결과가 같아 보이는 착시가 생긴다).
    before = weighted_score(bm25_score=1.0, dense_score=0.0)
    assert before == pytest.approx(0.3)

    time.sleep(0.01)
    config_file.write_text(
        CONFIG_YAML.replace("bm25_weight: 0.3", "bm25_weight: 0.6").replace(
            "dense_weight: 0.7", "dense_weight: 0.4"
        ),
        encoding="utf-8",
    )

    after = weighted_score(bm25_score=1.0, dense_score=0.0)
    assert after == pytest.approx(0.6)
    assert before != after


def test_singleton_get_config(config_file):
    reset_config()
    loader1 = get_config(config_file)
    loader2 = get_config(config_file)
    assert loader1 is loader2
    reset_config()


def test_real_config_yaml_loads():
    """저장소의 실제 config/config.yaml이 로드되고 필수 키를 포함하는지 확인."""
    reset_config()
    loader = get_config("config/config.yaml")
    assert loader.get("rag.bm25_weight") == 0.3
    assert loader.get("rag.dense_weight") == 0.7
    assert loader.get("gate.max_gate_attempts") == 3
    reset_config()
