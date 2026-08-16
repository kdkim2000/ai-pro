# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 이 저장소의 목적

삼성SDS **AI 인증 3단계(AI Professional) 과제**를 수행하는 저장소다. 과제명은 **「CR 영향도·요구사항 사전 분석 AI Agent」**(중공업IT파트).

**최종 산출물은 `docs/결과보고서.md` 하나다.** 코드는 그 자체가 목적이 아니라, 결과보고서의 `TBD`(실측값·동작 증빙·소스코드 설명)를 채우기 위한 수단이다. 어떤 작업을 할지 판단이 서지 않을 때는 **"이 작업이 결과보고서의 어떤 칸을 채우는가"**를 기준으로 결정한다.

**결국 하려는 것(`docs/TO-DO.md` §0)**: 담당자가 기억과 수작업 탐색에 의존해 알아내던
"이 CR이 어디에 영향을 주는지, 비슷한 걸 예전에 누가 했는지"를 AI가 초안으로 만들고
담당자는 확인만 하도록 바꾸는 것. RAG·LangGraph·Verifier·자기개선 루프는 전부 이
목적을 위한 수단이다 — **목업을 더 정교하게 만드는 작업 자체가 목적이 되지 않도록
매 결정마다 자문한다**("이게 검색/Skill/평가 로직을 개선하는가, 무대만 꾸미는가?").

```
docs/과제계획서.md (제안·심사 기준)  →  실제 구현 + 측정  →  docs/결과보고서.md (증빙)  →  docs/평가기준.md 심사
```

## 문서 지도

| 문서 | 역할 | 성격 |
|---|---|---|
| `docs/평가기준.md` | 심사 기준. 3개 평가항목 + **제한사항 4가지** | 불변 |
| `docs/과제계획서.md` | 제안서. ProjectView 위키 최종 제출본 | 불변(수정 시 위키 동기화 필요) |
| `docs/PRD.md` | 요구사항 정의서 (FR/PR/SR/QR/IR/DR/CO **56건**) + 추진 일정(마감 2026-10-30) | 진행하며 갱신 |
| `docs/ARCHITECTURE.md` | 아키텍처 결정 기록 (ADR **20건**, 선택지·트레이드오프) | 진행하며 갱신 |
| `docs/TO-DO.md` | **실행 계획**. Phase P0~P10, 이행 체크리스트 C1~C15 | 진행하며 갱신 |
| `docs/DATA-GUIDE.md` | 목업 데이터를 실제 사내 시스템 데이터로 동일 형식 전환하는 절차 | 진행하며 갱신 |
| `docs/DATA-AI-STRATEGY.md` | **데이터·AI 활용 근본 재검토** — 왜 목업이 그대로는 부족한지, AI가 실제로 기여하는 지점은 어디인지 | 원칙 문서, 안정적 |
| `docs/결과보고서.md` | **최종 산출물**. 현재 `TBD` 다수 | 진행하며 채움 |
| `docs/작업현황.md` | 세션 인계 노트 | 매 세션 갱신 |

작업 시작 전 `docs/TO-DO.md`와 `docs/작업현황.md`를 먼저 읽는다.

## 반드시 알아야 할 맥락 5가지

여러 문서와 외부 저장소를 교차 확인해야만 알 수 있는 사항이라 여기 기록한다.

### ① 과제 정의 문서가 두 개이고, 범위가 다르다

| | 외부 저장소 `docs/과제정의서.md` (2026-06) | **`docs/과제계획서.md` (2026-06-30)** |
|---|---|---|
| 범위 | CR접수→배포준비 **전주기 9단계 / 8 Skill** | **사전분석 7단계 / 핵심 2 Skill** |
| Pain Point | P1~P4 | P1~P3 |

**`docs/과제계획서.md`(후자)가 부서장 의견까지 받은 최종 제출본이며, 이것이 유일한 기준이다.** 외부 저장소의 넓은 설계(공수산정·Task분해·산출물생성·시스템등록·배포준비)는 참고만 하고 **범위를 따라가지 않는다.** 범위를 넓히면 평가기준 §2(완성도)에서 불리하다.

### ② 상류 저장소 `kdkim2000/ai-pro-agent`에 이식할 코드가 있다

인프라 계층은 실제로 동작하고, 지능 계층은 비어 있다.

- **신뢰할 수 있음(이식)**: `src/gate/*`(11종 check_type 완비한 확정 규칙 엔진), `src/skills/base.py`(재시도·신뢰도 에스컬레이션·감사로그), `src/agent/{state,router,nodes}.py`, `src/connectors/{base,factory,mock}`, `src/utils/*`, `T2-1` 브랜치의 `src/rag/{chunker,collector,preprocessor}.py`
- **비어 있음**: `src/skills/` 8개 중 7개가 `"[T3-N 구현 예정]"` 하드코딩 값을 반환하며 LLM·커넥터를 **전혀 호출하지 않는다.** `main`의 `src/rag/`는 빈 패키지다.

이식 대상별 상세와 **반드시 고쳐야 할 기존 결함 5건**은 `docs/TO-DO.md` §7에 있다. 그대로 복사하면 결함까지 옮겨온다.

### ③ 과제계획서의 핵심 기술 주장 3개가 상류 코드에 존재하지 않는다

전 브랜치 검색으로 확인했다. **BM25 키워드 검색 · 하이브리드 가중 RRF 융합 · Cross-encoder Reranker — 전부 없다.** `config/config.yaml`에 `bm25_weight: 0.3`, `dense_weight: 0.7`이 적혀 있으나 **어떤 파이썬 파일도 그 파일을 읽지 않는다.**

이 셋이 본 과제의 최대 공백이자 최우선 구현 대상이다(체크리스트 C6·C7·C8).

### ④ 목업 데이터를 일관되게 지어내면 AI 없이도 완벽하게 풀린다 — 그러면 아무것도 증명하지 못한다

P1을 완료한 뒤 `docs/DATA-AI-STRATEGY.md`에서 재검토한 결과다. 내가 직접 작성한
`oracle_schema.json`은 CR·코드와 항상 정합적이라, **딕셔너리 단독 조회만으로 영향도
분석이 100% 맞게 나온다.** 이러면 Skill 2가 코드베이스 검색과 LLM을 함께 쓰는 이유
(FR-008)를 아무것도 증명하지 못한다 — "AI 덕분"이 아니라 "내가 만든 답안지 덕분"이기
때문이다.

대응: **의도적으로 불완전한 픽스처**를 넣는다. `EQUIPMENT_AUDIT_LOG`는 FK 없이 존재해
Oracle 딕셔너리 조회로는 보이지 않고 코드 검색으로만 발견된다(`ARCHITECTURE.md` AD-013).
또한 두드림은 "CR이 실제로 무엇에 영향을 미쳤는가"를 관리하지 않는다 — `CRResolution`
(`data/mock/cr_resolutions.json`, PRD `DR-007`)이 그 Ground Truth이며, 실데이터 전환 시
두드림이 아니라 **Git 커밋 이력에서 CR ID를 역추적**해 재구성한다(`docs/DATA-GUIDE.md` §5).

새로운 목업 데이터나 골든셋을 추가할 때는 "이것이 결정론적 조회만으로 완벽히 풀리지는
않는가"를 항상 자문한다. 완벽히 풀린다면 AI의 기여를 증명하는 데 그 데이터는 쓸모가 없다.

### ⑤ 운영 코드베이스는 폴리글랏 100개 저장소이고, Oracle은 물리적 FK를 쓰지 않는다

사용자가 제공한 실제 정보다(`docs/DATA-AI-STRATEGY.md` 2차 검토, `ARCHITECTURE.md`
AD-014~016). 운영 코드는 **X-Platform UI + Spring 1.0 Java + Oracle**이 주력이고,
SpringBoot·C++ Builder·Entera·PowerBuilder·.NET·classic ASP가 섞인 **폴리글랏 저장소
약 100개**(Git 미사용 시스템 제외, `CO-009`)에 흩어져 있다 — **Python은 이 목록에
없다.** 1차 P1의 목업 코드베이스가 전부 Python이었던 것 자체가 오류였다(우리 Agent의
구현 언어와 검색 대상 코드베이스를 혼동함). 목업을 6개 저장소(Java 레거시 코어·
SpringBoot·PowerBuilder·C++Builder·classic ASP·.NET)로 전면 교체했다.

Oracle은 ExaData 통합 DB(약 2만 테이블)이고 **직접 접속이 불가**하며(간접 API/MCP
경유만, `CO-010`), 결정적으로 **어떤 테이블도 물리적 FK를 쓰지 않는다** — "숨은
의존성"(맥락 ④)은 예외가 아니라 전 테이블의 기본값이다. 영향도 분석은 "그래프 조회"가
아니라 문서화된 관계·명명 규칙·코드 사용 증거 세 신호를 LLM이 종합하는 **확률적
추론**이어야 한다(`ARCHITECTURE.md` AD-015). `ImpactResult`가 신뢰도·근거유형을 가진
`ImpactCandidate` 목록으로 재설계된 이유다.

**추가(2026-08-16)**: 이 100개 저장소는 개발인력 약 60명이 운영하며 하루 수십 건 PR로
상시 변경된다 — "전체를 주기적으로 배치 재임베딩"으로는 신선도를 보장할 수 없다는 것이
사용자 문제 제기로 드러났다(`DATA-AI-STRATEGY.md` 4차 검토, `ARCHITECTURE.md` AD-018).
대응: CR 단서로 저장소를 먼저 스코핑(3~10개)하고, 코드 컬렉션은 BM25를 주력(갱신
저비용)으로 Dense는 저빈도 큐레이션 대상에 한정하며, 최종 후보만 GitHub API로 라이브
재조회해 신선도를 확인한다. 이것도 P1처럼 "무대를 정교화"가 아니라 **P2/P3의 설계
방향 자체를 바꾼 것**이다 — §0 자문 원칙과 동일한 선상의 재검토다.

**추가 재검토(2026-08-16, 같은 날 재문제제기)**: 사용자가 "100개 저장소·2만 화면을
로컬에 다운로드해 색인하는 것 자체가 비효율적"이라고 다시 지적했고, 실제 사내 참조
문서("GitHub MCP Tools — AI 활용 가이드")를 확인한 결과 GitHub MCP가 `search_code`
(GitHub 전체 라이브 코드 검색)·`get_file_contents`를 이미 1급 tool로 제공함을 확인했다.
**결론을 한 단계 더 밀어붙였다: GitHub 코드는 사전 색인 자체를 생략한다**(`ARCHITECTURE.md`
AD-019). CR 이력·Confluence는 기존 RAG(사전 색인 + 자체 하이브리드 검색) 그대로 두고,
GitHub 코드만 `search_code`로 라이브 후보를 받아 그 위에 자체 BM25/Dense/RRF/Reranker를
재적용하는 2단계 파이프라인으로 바꿨다 — "GitHub 결과를 그대로 쓰지 않는다"를 코드
구조로 증명해 제한사항 2번 준수를 오히려 강화한다. `GitHubConnector` 인터페이스를
`search_code`/`get_file_contents`/`search_repositories`/`list_commits`/`get_commit`
5개로 전면 교체했다(실제 MCP tool 1:1 대응).

**사용자 확정(2026-08-16)**: ① Confluence MCP는 이 개발 세션에서 접속 불가. 사용자가
제공한 실제 사내 위키 문서("Confluence MCP Tools — AI 활용 가이드")를 확인한 결과,
**Confluence는 REST API가 아니라 MCP 전용**(직접 REST 호출 금지)이며 13개 tool 중
RAG 동기화에 쓰이는 4개(`searchContent`/`getPageByID`/`getChild`/`getSpaceInfoAll`)로
`ConfluenceConnector`를 재설계했다(`ARCHITECTURE.md` AD-017). ② Oracle 메타데이터
API는 별도 프로젝트가 구축 — **본 과제는 그 API가 반환할 데이터 스키마 계약을
정의하는 것까지가 산출물**이다(`docs/DATA-GUIDE.md` §4). 상세는
`docs/DATA-AI-STRATEGY.md` "사용자 확정 사항"·"3차 검토" 절.

### ⑥ 두드림 CR 스키마가 확정됐다 — 20개 필드, 요청ID는 `YYYYMM-N00000` 형식

사용자가 두드림이 실제로 관리하는 필드 전체를 제공했다(`ARCHITECTURE.md` AD-020).
`CRInfo`는 더 이상 8개 필드 최소 스키마가 아니라 **요청ID·시스템·서브시스템·화면ID·
화면명·요청제목·요청내용·조치계획·조치결과·요청상태·요청유형·MSP등록일시·신청자·
신청부서·요청일시·접수일시·담당자·PI담당자·CI담당자·조치완료일시** 20개 필드다.
`created_at`(우리가 임의로 상정했던 필드)은 폐기되고 실제로 존재하는 4개의 서로 다른
시각(`msp_registered_at`/`requested_at`/`received_at`/`resolved_at`)으로 대체됐다 —
`get_recent_crs`는 이제 `received_at`(접수일시) 기준으로 정렬한다. 요청ID 형식도
`CR-YYMM-NNN`(예: `CR-2607-001`)에서 확정된 `YYYYMM-N00000`(예: `202607-N00001`)으로
전면 교체했다 — `data/mock/`의 세 JSON(`cr_history.json`·`cr_resolutions.json`·
`commits.json`)과 이 문서를 포함한 활성 설계 문서 전체에 일관 반영했다. 과거
작업이력(`docs/work-history/*.md`)은 당시 표기를 그대로 둔다(맥락 ④의 `202609-N00005`도
이번에 이 규칙을 따라 갱신됐다).

또한 "요청유형"(`cr_type`)이 **두드림 원본에 실제로 존재하는 필드**임이 드러났다 —
1차 설계가 "파생 규칙이 필요할 것"으로 가정했던 것은 Confluence의 "REST일 것"이라는
가정이 틀렸던 것과 같은 종류의, **검증 없이 가정하는 것의 위험**을 다시 보여준 사례다.

## 기술 선택을 지배하는 제약

`docs/평가기준.md`의 **제한 사항 2번 — "AI시스템에 단순 연결하여 호출한 결과를 그대로 사용하는 경우 (프롬프트 엔지니어링 만으로는 불가)"** 가 이 저장소의 기술 결정을 지배한다.

따라서:

- **BM25는 순수 Python으로 직접 구현한다.** `rank_bm25` 등 라이브러리를 `pip install`해서 끝내지 않는다. 역색인·TF·IDF·문서길이 정규화를 직접 작성한다. (라이브러리가 있으면 결과 일치 검증용으로만 쓴다)
- **RRF 융합 수식을 직접 구현한다.** `score = Σ wᵢ / (k + rankᵢ)`
- **검증 게이트는 LLM을 호출하지 않는다.** Config 확정 규칙으로 100% 재현 가능해야 한다. 게이트가 LLM을 부르지 않음을 테스트로 보장한다.
- **LangGraph는 오케스트레이션 프레임워크로만 쓴다.** 검색 파이프라인·게이트·Skill 로직은 자체 개발한다 (제한사항 4번: 단일 오픈소스 그대로 제출 금지).

"라이브러리를 붙이면 빨리 끝나는데"라는 판단이 들면, 그 지점이 바로 평가 배점이 걸린 곳이다.

## 완료의 정의

`docs/TO-DO.md` §4의 **이행 체크리스트 C1~C15**가 완료 기준이다. 과제계획서가 명시적으로 약속한 항목들이며, 하나라도 코드에 없으면 평가기준 §2("제안한 내용이 충실하게 구현되었는가")에서 감점된다.

Phase를 끝냈다고 판단하기 전에 해당 Phase에 배정된 C 항목이 실제로 동작하는지 확인한다.

우선순위: **P3(검색 파이프라인)과 P7(평가 하네스)에 공수를 집중한다.** P3는 제한사항 2번 회피의 직접 근거이고, P7의 Ablation 비교표(Dense-only vs Hybrid vs Hybrid+Rerank의 Recall@5)가 결과보고서 「성능 개선 포인트」를 채우는 유일한 수단이다.

## 현재 상태와 개발 명령

**P0(부트스트랩)·P1(도메인·목업) 완료.** 설정 로더, 도메인 모델 5종, Connector 4종(Mock),
목업 데이터셋(`data/mock/`)이 갖춰져 있다. 다음은 P2(인덱싱)다. 진행 상태는
`docs/TO-DO.md`의 「진행 상태」 표를 신뢰한다.

환경: Python 3.12.10. `.venv`에는 P0~P1에서 실제로 쓰는 경량 의존성만 설치되어 있다
(langgraph·fastapi·sentence-transformers는 P4·P8·P2~P3에서 실제로 그 코드를 작성할 때
설치한다 — 미리 깔아두지 않는다).

```bash
source .venv/Scripts/activate            # Windows Git Bash (venv는 P0에서 이미 생성됨)
pip install -r requirements.txt          # 새 Phase에서 무거운 의존성이 필요해지면 그때 설치

pytest                                    # 전체 테스트 (현재 30개, 전부 통과)
pytest tests/test_connectors.py           # 단일 파일
pytest tests/test_connectors.py::TestOracleMockConnector::test_get_dependencies_returns_expected_relations  # 단일 테스트
pytest -k "config or connector"           # 패턴 매칭

python -m eval.retrieval_ablation        # (P7에서 작성 예정) Recall@5 Ablation
uvicorn src.api.main:app --reload        # (P8에서 작성 예정) 동작 증빙용 UI
```

### P0에서 해결한 것 — 죽은 설정 문제

상류 저장소의 가장 큰 구조적 결함은 `config/config.yaml`을 **아무도 읽지 않는다**는 점이었다.
`src/config/loader.py`가 이를 해결한다 — `${VAR}`/`${VAR:-기본값}` 치환, mtime 기반 핫리로드.
전 모듈은 `from src.config import get_config`로만 파라미터를 읽는다(원칙 P4). 상세 근거는
`docs/work-history/P0_부트스트랩.md` 참조.

### P1에서 만든 것 — 도메인 모델·목업 데이터·Connector

- `src/models/`: `CRInfo`·`SearchHit`·`ImpactCandidate`/`ImpactResult`·`GateResult`·
  `AnalysisReport`·`CRResolution` (Pydantic)
- `src/connectors/`: 두드림·GitHub·Confluence·Oracle 4종 ABC + `factory.get_connector()` +
  `mock/` 구현체. `USE_MOCK_CONNECTORS` 미설정 시 기본값은 Mock(CO-005)이며, 실 연동을
  요청하면 `NotImplementedError`로 명확히 알린다 — 조용히 실패하지 않는다.
  `OracleConnector`에 `find_related_by_naming()` 포함(맥락 ⑤).
- `data/mock/`: CR 이력 36건(3유형×12), **폴리글랏 저장소 6개**(Java·SpringBoot·
  PowerBuilder·C++Builder·ASP·.NET), 헤딩 구조를 가진 Confluence 문서, Oracle 스키마
  24개(도메인 15 + 노이즈/후보 9). 전부 같은 도메인(생산관리·자재관리) 용어를 공유하도록
  설계해, P5(영향도 분석)에서 실제로 의미 있는 연쇄를 보여줄 수 있게 했다.
- **`docs/DATA-GUIDE.md`**: 이 목업과 동일한 형식으로 실제 사내 시스템에서 데이터를
  내려받는 절차. 사내망 전환 시 코드를 고치지 않고 `data/mock/` → `data/real/` 교체만으로
  연동되게 하는 것이 목적이다. 두드림·GitHub·Confluence의 필드명은 검증되지 않은
  템플릿이므로, 실제 연동 전에 반드시 사내 시스템 문서로 재확인해야 한다.
- **(보강) `CRResolution`·`EQUIPMENT_AUDIT_LOG`**: 맥락 ④의 실행 결과. `data/mock/
  cr_resolutions.json`이 Ground Truth를, FK 없는 `EQUIPMENT_AUDIT_LOG`가 "딕셔너리만으로는
  불충분함"을 코드 수준에서 증명한다. 상세는 `docs/DATA-AI-STRATEGY.md`.
- **(2차 재검토) 폴리글랏 저장소·무FK Oracle**: 맥락 ⑤의 실행 결과. 상세는
  `docs/DATA-AI-STRATEGY.md` 2차 검토(검토 4~6).

## 목표 아키텍처

`docs/TO-DO.md` §5에 전체 트리가 있다. 큰 그림만 옮기면:

```
CR 접수(두드림) → 유사사례 검색(RAG) → 영향도 분석(Oracle+코드) → 리포트 초안
                                                                      ↓
              이력 축적 ← HITL 검수 ← 검증 게이트(확정 규칙)
```

- **`src/rag/`** — 검색 계층. `chunking/`(코드 AST·문서 헤딩·CR 건단위 3종) → `bm25.py` + `store.py` → `hybrid.py`(가중 RRF) → `reranker.py`(CrossEncoder→LLM→identity **3단 fallback**)
- **`src/agent/`** — LangGraph 상태머신. CR 유형별 조건 분기(`new_dev`/`feature_change`/`db_change`, DB변경은 영향도 분석 선행), HITL `interrupt()`, 에러 복구
- **`src/gate/`** — LLM을 부르지 않는 확정 규칙 검증. 영향 누락 시 리포트 확정을 **차단**
- **`src/llm/`** — Provider 추상화(mock/openai/claude/aipro). **Mock으로 파이프라인을 완주시킨 뒤** 실제 키를 주입한다
- **`src/connectors/`** — 사내 시스템(두드림·GitHub·Confluence·Oracle 19c)은 인터페이스로만 규격화. PoC는 `data/mock/` 합성 데이터로 동작하고, 사내망에서는 어댑터 교체만으로 연결되어야 한다
- **`eval/`** — 결과보고서 정량 근거 산출. 골든셋 대비 Recall@5·누락률·소요시간

**HITL 원칙은 코드 수준에서 지킨다.** Agent는 리포트 초안 생성·점검까지만 수행하고, 확정과 후속 착수는 담당자가 결정한다. 외부 부작용을 일으키는 동작은 HITL 승인 없이 실행될 수 없어야 한다.

## 작업 기록 프로토콜

**과정을 기록하는 것이 이 과제의 요구사항이다.** 결과보고서 「과제 수행 결과」와 「제안 사항 달성 내역」은 이 기록에서 나온다. Phase를 완료할 때마다 아래를 수행한다.

1. **`docs/work-history/P<N>_<제목>.md` 작성** — 무엇을 만들었는지, 왜 그렇게 결정했는지, 무엇이 막혔고 어떻게 풀었는지, 측정한 수치. 결정의 *근거*를 남긴다. 코드만 보면 알 수 없는 것을 적는다.
2. **`docs/TO-DO.md` 갱신** — 진행 상태 표의 해당 Phase, 그리고 완료된 C 항목의 상태
3. **`docs/작업현황.md` 갱신** — 다음 세션이 이어받을 수 있도록
4. **커밋** — `feat: P<N> <제목>` / 기록은 `docs: P<N> 작업이력 추가`

측정값(Recall@5, 소요시간, 누락률 등)은 **재현 가능한 형태로** `docs/measurements/`에 남긴다. 결과보고서에 들어갈 수치는 전부 여기서 인용한다.

## 주의

- `docs/작업현황.md`가 두 차례 원인 불명으로 사라진 적이 있다(훅 설정 없음). 세션 종료 전 존재 여부를 확인한다.
- 문서는 한국어로 작성한다. 코드 주석·커밋 메시지도 한국어를 기본으로 한다.
- 목업 데이터 기반 PoC임을 결과보고서에 투명하게 밝히고, 사내망 실측 계획을 함께 기재한다. 과제계획서가 이미 "1단계 PoC 검증 → 사내망 실측·확정" 2단계로 서술하고 있으므로 이는 계획 이행이지 미달성이 아니다.
