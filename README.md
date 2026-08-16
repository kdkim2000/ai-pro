# CR 영향도·요구사항 사전 분석 AI Agent

삼성SDS AI 인증 3단계(AI Professional) 과제. 중공업IT파트에 접수되는 CR(Change Request)의
사전 분석 단계(요구사항 구체화·영향도 분석)를 자동화하는 Agent를 구현한다.

**최종 산출물은 `docs/결과보고서.md`다.** 이 저장소의 코드는 그 보고서의 실측값·동작 증빙을
채우기 위한 수단이다. 자세한 배경은 `CLAUDE.md`를 읽는다.

## 문서

작업을 시작하기 전에 순서대로 읽는다.

| 문서 | 역할 |
|---|---|
| `CLAUDE.md` | 저장소 운영 원칙, 반드시 알아야 할 맥락 |
| `docs/평가기준.md` | 심사 기준 및 제한사항 |
| `docs/과제계획서.md` | 제안서 (ProjectView 최종 제출본) |
| `docs/PRD.md` | 요구사항 정의서 (FR/PR/SR/QR/IR/DR/CO 53건) + 추진 일정 |
| `docs/ARCHITECTURE.md` | 아키텍처 결정 기록 (ADR 12건, 선택지·트레이드오프) |
| `docs/TO-DO.md` | 실행 계획: Phase P0~P10, 이행 체크리스트 C1~C15 |
| `docs/DATA-GUIDE.md` | 목업 데이터를 실제 사내 시스템 데이터로 동일 형식 전환하는 절차 |
| `docs/DATA-AI-STRATEGY.md` | 데이터·AI 활용 근본 재검토 — AI가 실제로 기여하는 지점은 어디인가 |
| `docs/작업현황.md` | 세션 인계 노트 |

## 개발 환경

```bash
python -m venv .venv
source .venv/Scripts/activate   # Windows Git Bash
pip install -r requirements.txt
cp .env.sample .env             # 필요 시 실제 키 채움 (기본은 Mock으로 동작)
```

## 테스트

```bash
pytest                                    # 전체 테스트
pytest tests/test_config_loader.py        # 단일 파일
pytest tests/test_config_loader.py::test_config_change_affects_computed_behavior  # 단일 테스트
pytest -k "config"                        # 이름 패턴 매칭
```

## 설정

모든 파라미터(검색 가중치·Top-k·임계값·재시도 횟수 등)는 `config/config.yaml`에서 읽으며,
어떤 모듈에서도 하드코딩하지 않는다(`CLAUDE.md` 원칙 P4, `docs/PRD.md` QR-007).

```python
from src.config import get_config

config = get_config()
w_bm25 = config.get("rag.bm25_weight")   # config.yaml을 고치면 재시작 없이 다음 조회부터 반영됨
```

`${VAR}` 형식은 환경변수로 치환되고, `${VAR:-기본값}` 형식은 미설정 시 기본값을 쓴다.

## 현재 상태

`docs/TO-DO.md`의 **P0(부트스트랩)** 완료. 디렉터리 골격과 설정 로더가 갖춰졌고, 그 위에
Phase 순서(P1 도메인·목업 → P2 인덱싱 → P3 검색 파이프라인 → …)대로 기능이 추가된다.
진행 상태는 `docs/TO-DO.md`의 「진행 상태」 표와 `docs/작업현황.md`에서 확인한다.
