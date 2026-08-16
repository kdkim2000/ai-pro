"""config.yaml 로더 — ${VAR} 환경변수 치환 + mtime 기반 핫리로드.

상류 저장소(kdkim2000/ai-pro-agent)의 config.yaml은 어떤 모듈에서도 읽히지 않는 죽은 설정이었다
(CLAUDE.md 참조). 이 모듈은 그 문제를 해결하기 위한 단일 진입점이다 — 검색 가중치·Top-k·
임계값·재시도 횟수 등 모든 파라미터는 반드시 get_config()를 거쳐 읽는다.
"""

from __future__ import annotations

import copy
import os
import re
import threading
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv

_ENV_VAR_PATTERN = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)(:-[^}]*)?\}")


def _substitute_env_vars(value: Any) -> Any:
    """문자열에 포함된 ${VAR} / ${VAR:-기본값}을 환경변수로 치환한다. dict·list는 재귀 처리."""
    if isinstance(value, dict):
        return {k: _substitute_env_vars(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_substitute_env_vars(v) for v in value]
    if isinstance(value, str):

        def _replace(match: re.Match) -> str:
            var_name = match.group(1)
            default_part = match.group(2)
            default = default_part[2:] if default_part else None
            env_value = os.environ.get(var_name)
            if env_value is not None:
                return env_value
            if default is not None:
                return default
            return match.group(0)

        return _ENV_VAR_PATTERN.sub(_replace, value)
    return value


class ConfigLoader:
    """config.yaml을 읽고 dotted-key 조회를 제공한다. 파일이 바뀌면 다음 조회 시 자동 반영된다."""

    def __init__(
        self,
        config_path: str | Path = "config/config.yaml",
        env_path: str | Path | None = ".env",
    ) -> None:
        self._config_path = Path(config_path)
        self._env_path = Path(env_path) if env_path else None
        self._lock = threading.Lock()
        self._mtime: float | None = None
        self._data: dict[str, Any] = {}
        self._load_env()
        self.reload(force=True)

    def _load_env(self) -> None:
        # .env가 없어도 조용히 통과한다 — PoC 단계는 Mock Provider로 완주 가능해야 하므로
        # 환경변수 미설정이 치명적 오류가 되면 안 된다 (CLAUDE.md의 Mock-first 원칙).
        if self._env_path and self._env_path.exists():
            load_dotenv(self._env_path, override=False)
        else:
            load_dotenv(override=False)

    def reload(self, force: bool = False) -> bool:
        """파일이 변경되었으면 다시 읽는다. 실제로 다시 읽었으면 True."""
        if not self._config_path.exists():
            raise FileNotFoundError(f"설정 파일을 찾을 수 없습니다: {self._config_path}")

        current_mtime = self._config_path.stat().st_mtime
        with self._lock:
            if not force and self._mtime is not None and current_mtime == self._mtime:
                return False
            with open(self._config_path, "r", encoding="utf-8") as f:
                raw = yaml.safe_load(f) or {}
            self._data = _substitute_env_vars(raw)
            self._mtime = current_mtime
            return True

    def get(self, dotted_key: str, default: Any = None) -> Any:
        """예: get("rag.bm25_weight") → rag: {bm25_weight: ...} 를 조회."""
        self.reload()
        node: Any = self._data
        for part in dotted_key.split("."):
            if isinstance(node, dict) and part in node:
                node = node[part]
            else:
                return default
        return node

    @property
    def data(self) -> dict:
        self.reload()
        return copy.deepcopy(self._data)


_default_loader: ConfigLoader | None = None
_default_lock = threading.Lock()


def get_config(config_path: str | Path = "config/config.yaml") -> ConfigLoader:
    """프로세스 전역 싱글턴. 최초 호출 시 config_path로 로드하고, 이후 호출은 인자를 무시한다."""
    global _default_loader
    with _default_lock:
        if _default_loader is None:
            _default_loader = ConfigLoader(config_path)
        return _default_loader


def reset_config() -> None:
    """테스트 전용: 싱글턴을 초기화한다."""
    global _default_loader
    with _default_lock:
        _default_loader = None
