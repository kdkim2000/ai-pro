# TO-DO — AI Pro 인증과제 실행 계획서

> 이 문서는 `docs/평가기준.md`에 부합하는 `docs/결과보고서.md`를 완성하기 위해, `docs/과제계획서.md`가 제안한 시스템을 실제로 구현하는 전체 실행 계획이다.

---

## 0. 결국 하려는 것 — 목적 재확인과 실행 전략 (2026-08-16 재검토)

> P1에서 네 차례(원안·데이터전략·실운영반영·Confluence계약)에 걸쳐 목업을 정교화한
> 뒤, "이게 정말 목적에 기여하는가"를 다시 물었다. `docs/과제계획서.md`를 다시 읽고
> 정리한 결과다.

### 결국 하려는 것 (한 문단으로)

두드림에 CR이 접수되면 "이 변경이 어디에 영향을 주는지, 비슷한 걸 예전에 누가
했는지"를 담당자가 **기억과 수작업 탐색**에 의존해 알아내던 것을, AI가 **초안**을
만들어 담당자는 **확인만** 하도록 바꾸는 것 — 그래서 (P1)영향 범위를 놓치는 일을
줄이고, (P2)과거 지식을 재사용하고, (P3)분석 시간·품질 편차를 줄인다. **이것이
전부다.** RAG·LangGraph·Verifier·Reranker·자기개선 루프는 전부 이 목적을 위한
**수단**이지 목적 자체가 아니다.

이 기준으로 보면, 지금까지의 목업 정교화(폴리글랏 6저장소·무FK 24테이블·노이즈
문서·실제 MCP 계약)는 **"AI가 실제로 기여한다는 것을 증명할 무대를 만드는 일"**이었다
— 무대 자체가 목적이 되면 안 된다. 무대는 이제 충분하다(이질성·희소신호·노이즈·실제
계약 전부 확보). **다음은 그 무대 위에서 실제로 기여하는 부분(검색·Skill·평가)을
만드는 것**이고, 그것이 P2~P7이다.

### 역방향 설계 — 인증 통과를 위해 무엇이 반드시 있어야 하는가

`docs/평가기준.md`에서 거꾸로 짚는다.

| 평가기준 | 통과 조건 | 없으면 |
|:---|:---|:---|
| §1 과제정의 | Pain Point별 지표(누락률·Recall·시간·채택률)가 **실측**되어야 함 | P7 없이는 결과보고서가 목표치만 있고 실측치가 없음 |
| §2 완성도 | 제안한 E2E 7단계·5개 AI기술이 **실제로 동작** | P4~P6 없이는 "제안만 하고 안 만든" 것 |
| §3 기술활용도 | 기술 선택의 타당성 + **최적화 효과 실측** | P3(자체구현)·P7(Ablation) 없이는 심사의 핵심 배점을 못 받음 |

**결론**: 지금 가장 시급한 건 **P2(청킹)→P3(검색)**이다. 이게 없으면 P5·P6·P7이
전부 밀리고, 결과보고서의 "성능 개선 포인트"를 증명할 근거 자체가 없다. 목업을 더
정교화하는 것보다 P2/P3를 시작하는 것이 지금 시점의 최우선 순위다.

### 차선책 매트릭스 — 매끄럽게 안 풀릴 때

| 리스크 | 차선책 |
|:---|:---|
| Java AST 파서(`javalang`/`tree-sitter-java`) 사내망 미설치 | 구조적 fallback 청킹(정규식 기반 경계 탐지)으로 강등. "AST 청킹 가능 언어가 사실상 없었다"를 정직한 발견으로 결과보고서에 기재 |
| 임베딩/Reranker 모델 다운로드 실패 | `sentence-transformers` → 실패 시 OpenAI 임베딩 → 그것도 실패 시 해시 기반 Mock + 측정조건을 결과보고서에 명시 |
| Oracle API(별도 프로젝트)가 제때 완성되지 않음 | 계약(`docs/DATA-GUIDE.md` §4)은 이미 정의됨 — PoC는 끝까지 Mock으로 완결. 실측은 "API 준비되는 대로" 후속 작업으로 명시(과제계획서의 "1단계 PoC → 사내망 실측" 논리와 일치) |
| LLM API 키 미확보 | Provider 추상화의 Mock으로 E2E 완주, 키 확보 시 교체만으로 실측 |
| **3신호(문서화·명명규칙·코드증거) 종합의 정밀도가 낮게 나옴** | LLM 프롬프트에 신호별 가중치를 명시하고, 최종 신뢰도가 임계값 미만이면 자동 HITL 에스컬레이션(원칙에 이미 있음). 골든셋으로 임계값 튜닝 |
| **목업을 더 정교화하고 싶은 유혹** | 매 결정마다 자문: "이게 검색/Skill/평가 로직 자체를 개선하는가, 목업을 더 그럴듯하게 만들 뿐인가?" 후자면 스킵하고 P10의 "한계" 서술로 남긴다 |
| 개발 동결일(10-22)까지 전 범위를 못 끝냄 | 필수(P2·P3·P5·P6·P7) vs 여력 시(P8·P9) 우선순위를 지킨다(§10 "범위 초과" 리스크와 동일) |
| **코드 소스가 60명·일 수십 PR로 상시 변경되어 전량 배치 재임베딩이 신선도를 못 따라감** + **100개 저장소·2만 화면을 로컬에 내려받아 색인하는 구성 자체가 비효율적** | **GitHub 코드는 사전 색인을 아예 생략한다** — 스코핑(`search_repositories`) → GitHub MCP `search_code`로 라이브 후보 생성 → 그 후보에 자체 BM25/Dense/RRF/Reranker 재적용 → `get_file_contents`로 최종 확인. `ARCHITECTURE.md` AD-018(스코핑 원칙)→**AD-019(사전 색인 생략, 확정)**, `GitHubConnector` 인터페이스·`config.yaml`의 `github_live` 절로 반영 완료 |

---

## 1. 목적

**최종 산출물은 `docs/결과보고서.md`다.**

결과보고서는 "실제로 만든 것"을 증빙하는 문서다. 현재 초안은 과제계획서 내용으로 채울 수 있는 부분만 작성되어 있고, 아래 항목이 전부 `TBD`로 비어 있다.

- 제안 사항 달성/미달성 내역
- 정량적 성과지표 4종의 실측값
- 성능 개선 포인트의 개선 전/후 수치
- 시스템 동작 증빙 (화면·로그·데이터)
- 시스템 구조 다이어그램
- 소스코드 설명

이 빈칸은 문서 작업으로는 채울 수 없다. **과제계획서가 제안한 「CR 영향도·요구사항 사전 분석 AI Agent」를 실제로 구현하고 측정해야** 채워진다. 따라서 본 계획의 실질은 "시스템 구현 계획"이며, 그 결과물이 결과보고서로 환원된다.

```
docs/과제계획서.md (제안)
        │
        ▼
   실제 구현 + 측정  ←── 본 TO-DO의 범위
        │
        ▼
docs/결과보고서.md (증빙)
        │
        ▼
   docs/평가기준.md 심사
```

---

## 2. 전제 조건

| 항목 | 결정 사항 |
|---|---|
| **데이터 환경** | 목업/합성 데이터로 PoC 구축. 사내 시스템(두드림·GitHub Enterprise·Confluence·Oracle 19c)은 Connector 인터페이스로 규격화만 해두고, 사내망에서는 어댑터 교체만으로 연결되도록 설계 |
| **LLM 백엔드** | Provider 추상화. Mock LLM으로 파이프라인을 완주시킨 뒤 실제 키(사내 AI Pro / OpenAI / Claude)를 주입 |
| **UI** | FastAPI + 간단한 프론트엔드 (동작 증빙 캡처용) |
| **기준 저장소** | 로컬 `E:\apps\ai-pro`에서 새로 시작하되, 기존 `kdkim2000/ai-pro-agent`의 검증된 모듈을 **선별 이식** |
| **과제 범위** | 사전분석 2 Skill(요구사항 구체화·영향도 분석) 완성이 우선. 여력 시 1–2개 추가하여 "초과 달성" 항목으로 기재 |

**현재 상태**: 로컬 저장소는 `git init`만 된 상태(커밋 0건, 원격 미연결). 환경은 Python 3.12.10 + pip only.

---

## 3. 범위 확정

### 과제 정의 문서가 두 개이며 범위가 다르다

조사 결과, 서로 다른 두 버전의 과제 정의가 존재한다.

| 구분 | 저장소 `docs/과제정의서.md` (2026-06) | **ProjectView `docs/과제계획서.md` (2026-06-30)** |
|---|---|---|
| 파이프라인 | CR접수 → 배포준비 **전주기 9단계** | **사전분석 7단계** |
| Skill 수 | 7~8종 (공수산정·산출물·등록지원·배포준비 포함) | **핵심 2종** (요구사항 구체화·영향도 분석) |
| Pain Point | P1~P4 | **P1~P3** |
| 상태 | 초기 설계안 | **부서장 의견까지 받은 최종 제출본** |

### 결정: ProjectView 과제계획서를 기준으로 한다

**근거**

1. 심사 대상 문서는 최종 제출본인 과제계획서이며, 결과보고서는 "제안서 대비 달성 현황"을 서술하는 구조다. 기준이 되는 제안서가 곧 과제계획서다.
2. 범위가 좁아야 평가기준 §2 "제안한 내용이 충실하게 구현되었는가 / 결과물의 완성도가 높은가"에 유리하다. 8개 Skill을 얕게 만드는 것보다 2개를 깊게 완성하는 편이 낫다.
3. 과제계획서 자체가 "빈발 유형 CR부터 적용 후 점진 확대"를 명시하고 있어, 좁은 범위가 곧 계획 이행이다.

### 대상 파이프라인 (E2E 7단계)

```
① CR 접수(두드림)
② 유사 사례 검색 (GitHub·Confluence·CR이력 RAG 하이브리드 + Reranker)
③ 영향도 분석 (Oracle 딕셔너리 의존성 + 코드베이스 조회)
④ 사전 분석 리포트 초안 생성
⑤ 검증 게이트 (확정 규칙 점검)
⑥ HITL 검수 (담당자 확인·보정)
⑦ 완료 처리 및 이력 축적 → 차기 재활용
```

**범위 밖**: 공수 산정, Task 분해, 산출물 초안 생성, 시스템 등록 지원(JSM·마스터·사전), 배포 준비(PR·Release). 확장 가능한 형태로 두되 구현하지 않는다.

---

## 4. 제안서 이행 체크리스트

평가기준 §2를 통과하려면 과제계획서가 **명시적으로 약속한** 아래 항목이 전부 코드로 존재해야 한다. 각 항목은 반드시 하나 이상의 Phase에 배정된다.

| # | 제안서 약속 | 근거 위치 | 현 상태 | 담당 Phase |
|---|---|---|---|---|
| C1 | E2E 7단계 파이프라인 | 개선방법 | 부분 (전주기 13노드 → 축소 필요) | P4 |
| C2 | LangGraph 상태머신 DAG + CR 유형 3분기(신규/변경/DB변경) | 개선방법·AI기술② | 이식 가능 | P4 |
| C3 | HITL 중단점 `interrupt()` — 리포트 검수 지점 | 개선방법·AI기술② | 이식 가능 (결함 수정) | P4 |
| C4 | 에러 복구 — 오류 노드 + 재시도 + 신뢰도 에스컬레이션 | AI기술② | 이식 가능 | P4 |
| C5 | 청크 전략 3종 — 코드 AST(**Java만**, 사전 색인이 아니라 P3 라이브 후보 재순위화 시 즉석 적용, AD-019) / 문서 Markdown 헤딩 / CR 건단위, **비-Java 언어는 구조적 fallback** | AI기술①·최적화 | 설계 원칙 확정(AD-014), T2-1 청킹 골격 참고 | P2·P3 |
| C6 | **하이브리드 검색 — BM25 0.3 + Dense 0.7 가중 RRF** | AI기술①·최적화 | ❌ **전무** | **P3** |
| C7 | **순수 Python BM25 직접 구현** (라이브러리 미가용 대비) | 최적화 | ❌ **전무** | **P3** |
| C8 | **Cross-encoder Reranker + 3단 fallback** | AI기술①·최적화 | ❌ **전무** | **P3** |
| C9 | Oracle 메타데이터 연동(**물리적 FK 없음 전제**, AD-015) | AI기술③·최적화 | 커넥터 완료(`get_dependencies`+`find_related_by_naming`) + **딕셔너리 단독으로는 불충분함을 증명하는 픽스처(`EQUIPMENT_AUDIT_LOG`) 확보** | P5 |
| C10 | 확정 규칙 검증 게이트 — LLM 미호출, Config 기반 | AI기술④·최적화 | 이식 가능 (규칙 재작성) | P6 |
| C11 | 이력 축적 → 벡터 재색인 자기개선 루프 | AI기술⑤ | ❌ 신규 | P9 |
| C12 | Config 파라미터화 + TTL 캐싱 + 토큰 절감 | 최적화 | ❌ **config.yaml 미배선** | P0·P5 |
| C13 | 민감정보 정규식 마스킹 (LLM 전달 전) | 최적화·안전성 | ❌ 신규 | P6 |
| C14 | 전 단계 감사 로그 + 판단 근거 인용 | 안전성 | 부분 | P6 |
| C15 | 골든셋 회귀 테스트 (신규개발·기능변경·DB변경 3종) | 최적화·QA | ❌ 신규 | P7 |

> **C6·C7·C8·C10이 최우선이다.** 이 네 항목이 평가기준 §3(기술 활용도)의 핵심 증거이자, 제한사항 2번(단순 AI 호출 결과를 그대로 사용) 회피의 직접적 근거다. 공수를 여기에 가장 많이 배분한다.

### 조사에서 확인된 사실 — 왜 C6·C7·C8이 최우선인가

기존 저장소 전체 브랜치를 검색해 확인했다.

- **BM25 키워드 검색 — 코드 없음** (`rank_bm25` 의존성조차 없음)
- **하이브리드 RRF 융합 — 코드 없음** (융합 로직 자체가 부재)
- **Cross-encoder Reranker — 코드 없음** (`sentence-transformers` 없음, LLM fallback도 없음)

`config/config.yaml`에는 `bm25_weight: 0.3`, `dense_weight: 0.7`, `reranker_top_k: 10`, `final_top_k: 5`가 적혀 있으나 **어떤 파이썬 파일도 이 파일을 읽지 않는다.** 설정값은 존재하지만 죽어 있고, 그 설정이 가리키는 기능도 없다.

즉 과제계획서가 기술 활용도의 근거로 내세운 3대 주장이 현재 코드로 뒷받침되지 않는다. 이것이 본 과제에서 반드시 채워야 할 가장 큰 공백이다.

---

## 5. 목표 저장소 구조

```
E:\apps\ai-pro\
├─ README.md  requirements.txt  pytest.ini  .env.sample  .gitignore
├─ config/
│   ├─ config.yaml            ★ 실제로 읽히도록 배선 (현재는 죽은 설정)
│   └─ gate_rules.yaml        사전분석 범위로 재작성
├─ docs/
│   ├─ 평가기준.md  과제계획서.md  결과보고서.md  작업현황.md  TO-DO.md
│   ├─ architecture.md        시스템 구조 다이어그램
│   └─ measurements/          측정 결과 (결과보고서 근거)
├─ src/
│   ├─ config/       설정 로더 (${VAR} 치환 + load_dotenv + 핫리로드)
│   ├─ models/       Pydantic: CRInfo · SearchHit · ImpactResult · GateResult
│   ├─ llm/          ★ Provider 추상화: base / mock / openai / claude / aipro
│   ├─ connectors/   base + factory + mock 4종 (두드림·GitHub·Confluence·Oracle)
│   ├─ rag/
│   │   ├─ chunking/   C5: code_ast.py · doc_md.py · cr_item.py
│   │   ├─ embedder.py   Provider 추상화
│   │   ├─ store.py      로컬 벡터 스토어 (numpy + sqlite)
│   │   ├─ bm25.py     ★ C7 순수 Python BM25
│   │   ├─ hybrid.py   ★ C6 가중 RRF 융합
│   │   └─ reranker.py ★ C8 CrossEncoder → LLM → identity 3단 fallback
│   ├─ skills/       base.py(이식) + s01_requirement.py + s02_impact.py
│   ├─ gate/         ★ C10 engine · loader · validator · reporter
│   ├─ agent/        state · nodes · router · workflow
│   ├─ report/       분석 리포트 생성 (근거 인용 포함)
│   ├─ feedback/     C11 이력 축적 + 재색인
│   ├─ utils/        logger(감사) · masker(C13) · cache(C12) · metrics
│   └─ api/          FastAPI + static 프론트
├─ data/
│   ├─ mock/         합성 CR 30건+ · 샘플 코드베이스 · Confluence 문서 · Oracle DDL
│   └─ golden/       C15: CR유형 3종 × 각 3건 이상
├─ eval/             retrieval_ablation.py · gate_eval.py · e2e_timing.py
└─ tests/
```

---

## 6. Phase 상세

### 의존 관계

```
P0 → P1 → P2 → P3 ─┐
      └──→ P4 ─────┴→ P5 → P6 → P7 → ┬→ P8 → P10
                                      └→ P9 ┘
```

---

### P0. 부트스트랩

**작업**

- [ ] 디렉터리 구조 생성, `.gitignore`·`.env.sample`·`pytest.ini` 작성
- [ ] `requirements.txt` 정의 (langgraph, langchain-core, pydantic, pyyaml, structlog, httpx, fastapi, uvicorn, pytest 등)
- [ ] **설정 로더 구현** — `config.yaml` 로드 + `${VAR}` 환경변수 치환 + `load_dotenv()` 호출 + 핫리로드
- [ ] 전 모듈이 설정 로더를 통해서만 파라미터를 읽도록 배선 (하드코딩 금지 규칙 확립)
- [ ] README 초안, git 첫 커밋

**DoD**: `pytest`가 통과하고, `config.yaml`의 값을 바꾸면 코드 동작이 실제로 바뀌는 것을 테스트로 확인

**충족**: C12 일부

---

### P1. 도메인 모델 · 목업 데이터 ✅ 완료 (2026-08-16)

**작업**

- [x] Pydantic 도메인 모델 (`CRInfo`, `SearchHit`, `ImpactResult`, `GateResult`, `AnalysisReport`) — `src/models/`
- [x] **합성 데이터셋 구축** — `data/mock/`
  - [x] CR 이력 36건 (신규 화면 개발 12 / 기능 변경 12 / DB 스키마 변경 12) — `cr_history.json`
  - [x] ~~샘플 Python 코드베이스~~ → **(2차 재검토로 대체) 폴리글랏 저장소 표본 6개**
    (Java Spring 1.0·SpringBoot·PowerBuilder·C++Builder·classic ASP·.NET) — `codebase/repo-*/`.
    실제 운영 코드베이스에 Python이 없다는 사실을 뒤늦게 발견해 전면 재구성함
    (`docs/DATA-AI-STRATEGY.md` 검토 4)
  - [x] Confluence 형식 개발/운영 문서 (헤딩 구조 포함) 3종 — `confluence/`
  - [x] Oracle DDL 스키마 + 의존성 관계(24개 테이블: 도메인 15 + 노이즈/후보 9) —
    `oracle_ddl.sql` + `oracle_schema.json`. 물리적 FK 없는 실 환경을 반영해 대부분
    FK 미선언 (`docs/DATA-AI-STRATEGY.md` 검토 5)
- [x] Connector ABC + Factory + Mock 4종 (두드림·GitHub·Confluence·Oracle) — `src/connectors/`
- [x] **(추가) 실데이터 전환 가이드** — `docs/DATA-GUIDE.md`. 목업과 동일 형식으로 사내
  시스템에서 실데이터를 내려받는 절차, 필드 매핑표(확인 필요 항목 명시), 검증 스크립트,
  적용 체크리스트. `data/real/`(gitignore 대상)이 그 목적지.
- [x] **(보강, 2026-08-16) 데이터·AI 활용 전략 재검토** — `docs/DATA-AI-STRATEGY.md`.
  "목업이 너무 정합적이어서 AI 없이도 완벽히 풀린다"는 근본 문제를 발견하고 반영:
  - `src/models/resolution.py::CRResolution` + `data/mock/cr_resolutions.json` 신규 —
    두드림에는 없는 "실제 영향" Ground Truth (PRD `DR-007`). `QR-001`·`PR-002` 실측의 기준선
  - `EQUIPMENT_AUDIT_LOG`를 FK 없이 추가 — Oracle 딕셔너리 조회만으로는 안 보이고 코드
    검색으로만 발견되는 "숨은 의존성" 픽스처 (`ARCHITECTURE.md` AD-013)
  - 이 둘을 `202609-N00005` 하나의 서사로 연결(사전 분석 예상과 실제 영향이 달랐던 근접 실패 사례)
  - 검증 테스트 4건 추가, 전체 37개 테스트 통과
- [x] **(2차 재검토, 2026-08-16) 실제 운영 환경 반영 — 사용자 제공 정보 기반 전면 재설계**.
  실 운영은 폴리글랏 ~100개 저장소(X-Platform·Spring 1.0 Java·SpringBoot·C++Builder·
  Entera·PowerBuilder·.NET·ASP), Confluence 1000페이지, ExaData 2만 테이블(직접 접속
  불가, **물리적 FK 미사용**)임을 반영:
  - `ImpactResult` 재설계 — `affected_tables`/`affected_programs`가 `list[str]`에서
    신뢰도·근거유형을 가진 `ImpactCandidate` 목록으로 변경 (`CRResolution`은 확정된
    사실이므로 그대로 유지 — 예측과 정답을 모델 수준에서 구분)
  - `OracleConnector.find_related_by_naming()` 신규 — 명명 규칙 기반 2차 신호.
    `get_dependencies()`는 "문서화된(documented, 희소함)" 관계로 의미 재정의
  - Oracle 목업에 노이즈/후보 테이블 9종 추가(24개 규모) — 명명 규칙 거짓양성 유발용
    3종(`HR_ATTENDANCE_LOG`·`FINANCE_INVOICE`·`SYSTEM_AUDIT_LOG`), 미문서화 진짜 관계
    2종(`PURCHASE_ORDER`·`WAREHOUSE_MASTER`), 순수 노이즈 4종
  - **코드베이스를 Python에서 폴리글랏 저장소 6개로 전면 교체** — 운영 코드베이스에
    Python이 없다는 것 자체가 1차 설계의 오류였음(`repo-legacy-core` Java Spring 1.0,
    `repo-api-gateway` SpringBoot, `repo-client-pb` PowerBuilder, `repo-desktop-cpp`
    C++Builder, `repo-intranet-asp` classic ASP, `repo-util-dotnet` .NET)
  - `GitHubMockConnector`를 다중 확장자·저장소 인식 구조로 재작성, `list_repos()` 추가
  - 테스트 8건 추가/개편, 전체 **45개 테스트 통과**
  - `docs/PRD.md`(CO-009·CO-010 신규, IR-002·IR-004·FR-008 개정, 요구사항 56건),
    `docs/ARCHITECTURE.md`(AD-014·015·016 신규, ADR 16건), `docs/DATA-GUIDE.md`,
    `CLAUDE.md`에 반영
  - **사용자 확정(2026-08-16)**: Oracle API는 별도 프로젝트 구축, 본 과제는 데이터
    스키마 계약만 정의 → `docs/DATA-GUIDE.md` §4를 API 계약 명세로 공식화(엔드포인트
    3개, 요청/응답 스키마 명시)
  - **(3차) Confluence 실제 MCP 계약 반영**: 사용자가 제공한 실제 사내 위키 문서
    ("Confluence MCP Tools — AI 활용 가이드")를 확인한 결과, **1차 설계(REST API)가
    틀린 전제였음이 드러남** — 사내 규정상 MCP 전용(직접 REST 호출 금지). 13개 tool
    중 RAG 동기화에 쓰이는 4개(`searchContent`/`getPageByID`/`getChild`/
    `getSpaceInfoAll`)로 `ConfluenceConnector` 전면 재설계. 참조 문서 §4.1의 배치
    동기화 절차를 그대로 채택(P2 설계를 바꾸지 않고 검증함). `data/mock/confluence/
    _metadata.json` 신규(버전·이력·스페이스·라벨), 노이즈 문서 2건(인사·재무) 추가.
    `ARCHITECTURE.md` AD-017 신규(ADR 17건). 테스트 8건 추가, 전체 51개 통과

**DoD**: 4개 커넥터 모두 목업 데이터를 조회하는 테스트 통과. 실제 시스템 어댑터는 인터페이스만 존재해도 됨
→ **충족**: `tests/test_connectors.py`(21개) + `tests/test_models.py`(6개), 전체 30개 테스트 통과

---

### P2. 인덱싱 파이프라인

> **3차 재검토로 범위 재축소됨** (`docs/DATA-AI-STRATEGY.md` 5차 검토,
> `ARCHITECTURE.md` AD-019): **GitHub 코드는 더 이상 사전 색인 대상이 아니다.**
> 100개 저장소·2만여 화면을 로컬에 내려받아 색인하는 구성 자체가 비효율적이라는
> 재검토 결과, GitHub MCP `search_code`를 실시간 조회하는 방식으로 대체했다 — 사전
> 색인 컬렉션은 **두드림 CR 이력·Confluence 문서 2개**로 줄어든다. 코드 청킹은
> P3의 "라이브 후보 재순위화" 단계에서 즉석으로 수행한다(아래 참조).

**작업**

- [ ] 청킹 2종 이식 및 결함 수정 (코드는 P2가 아니라 P3에서 즉석 처리, 아래 참조)
  - **문서**: Markdown 헤딩 섹션 단위 (Confluence는 HTML→마크다운 변환 순서 주의, AD-012)
  - **CR 이력**: 건 단위
- [ ] 임베딩 Provider 추상화 (mock / sentence-transformers / OpenAI)
- [ ] 로컬 벡터 스토어 (numpy + sqlite), **2개 컬렉션**(`confluence_docs`·`cr_history`) 분리
- [ ] 결정적 chunk_id 기반 멱등 업서트 (재색인 시 중복 방지)

**DoD**: 2개 컬렉션 인덱스 생성 완료, 재색인해도 문서 수가 증가하지 않음

**충족**: C5(문서·CR 이력 부분)

**이식 시 수정할 결함** → §7 참조

---

### P3. 검색 파이프라인 ★최우선

과제계획서의 기술 활용도 주장을 실제 코드로 만드는 단계. **가장 많은 공수를 배분한다.**
두드림·Confluence(사전 색인)와 GitHub 코드(사전 색인 없음, AD-019)는 1단계 후보 생성
방식이 다르지만 **2단계 자체 재순위화(BM25/Dense/RRF/Reranker)는 공유한다.**

**작업**

- [ ] **순수 Python BM25 직접 구현** (C7)
  - 역색인 구축, TF·IDF·문서길이 정규화 (`k1`, `b` 파라미터화)
  - 한국어 토크나이저 고려 (형태소 분석기 미가용 환경 대비 n-gram fallback)
  - 외부 BM25 라이브러리 없이 동작할 것 — 라이브러리 가용 시 결과 일치 검증
  - **GitHub 코드 경로**: 사전 색인된 코퍼스가 아니라 `GitHubConnector.search_code()`가
    반환한 라이브 후보(수십 건)에 매 질의마다 즉석으로 적용한다(`config.yaml`
    `github_live.candidate_pool_size`)
- [ ] **Dense 벡터 검색** — 임베딩 기반 코사인 유사도. GitHub 코드 경로는 라이브
      후보에 대한 즉석 임베딩(작은 배치)이며 사전 색인이 아니다
- [ ] **가중 RRF 융합** (C6)
  - `score = Σ wᵢ / (k + rankᵢ)`, 기본 `BM25 0.3 / Dense 0.7`, `k=60`
  - 가중치·`k`를 `config.yaml`에서 읽을 것 — GitHub 코드 경로는
    `rag.bm25_weight`/`dense_weight`가 아니라 `github_live.bm25_weight`/
    `dense_weight`(기본 0.5/0.5)를 사용
- [ ] **GitHub 코드 검색 파이프라인** (AD-019, C6~C8을 코드 소스에 적용)
  1. `GitHubConnector.search_repositories()`로 CR 단서 기반 저장소 스코핑(3~10개)
  2. `search_code()`로 라이브 후보 생성(`github_live.candidate_pool_size`)
  3. 위 BM25/Dense/RRF/Reranker를 후보 집합에 재적용해 최종 top-K 선정
  4. `get_file_contents()`로 최종 후보의 전체 내용을 다시 가져와 리포트에 포함
- [ ] **Reranker 3단 fallback** (C8)
  1. Cross-encoder (`ms-marco-MiniLM` 계열)
  2. 미설치 시 → LLM 기반 Reranker (Provider 경유)
  3. 그것도 불가 시 → identity (융합 순서 유지)
  - 어떤 단계가 선택됐는지 로그에 명시

**DoD**

- BM25·Dense·RRF·Reranker 각각 단위테스트 통과(두드림/Confluence의 사전 색인 경로+
  GitHub의 라이브 후보 경로 양쪽에서)
- 동일 질의에 대해 3가지 모드(Dense-only / Hybrid / Hybrid+Rerank)가 각각 다른 순위를 산출하는 것을 확인
- fallback 3단이 각각 강제 유도되어 동작하는 것을 테스트로 확인
- GitHub 경로: `search_repositories` → `search_code` → 재순위화 → `get_file_contents`
  전체 흐름이 하나의 CR 질의에 대해 E2E로 동작함을 확인

**충족**: C6, C7, C8

---

### P4. LangGraph 워크플로우

**작업**

- [ ] `AgentState` 정의 (사전분석 범위로 필드 축소)
- [ ] 노드 구성 (7단계 파이프라인 기준, 기존 13노드에서 축소)
- [ ] CR 유형별 Conditional Edge — `new_dev` / `feature_change` / `db_change`
  - `db_change`는 영향도 분석을 먼저 수행
- [ ] HITL 중단점 — 리포트 검수 지점
- [ ] 에러 복구 — 오류 처리 노드 + 단계별 재시도 정책 + 신뢰도 기반 에스컬레이션
- [ ] **§7의 결함 1·2·3 수정** (HITL 이중 중단 / 무한 자기루프 / 게이트 탈출구 없음)

**DoD**: 3가지 CR 유형이 각각 올바른 경로로 완주. 무한 루프가 발생하지 않는 것을 `max_steps` 테스트로 확인. HITL 중단 후 1회 resume으로 재개

**충족**: C1, C2, C3, C4

---

### P5. Skill 2종 구현

> **2차 재검토로 Skill 2 설계 변경됨** (`docs/DATA-AI-STRATEGY.md` 검토 5,
> `ARCHITECTURE.md` AD-015): 운영 Oracle은 물리적 FK가 없다. "딕셔너리 조회로 정답을
> 얻는다"가 아니라 **세 신호(문서화된 관계·명명 규칙·코드 사용 증거)를 LLM이 종합해
> 신뢰도를 매기는** 것이 Skill 2의 실제 작업이다. 최종 산출물은 `ImpactResult`
> (`ImpactCandidate` 목록, 각각 confidence·evidence_type·evidence 포함).

**작업**

- [ ] `BaseSkill` 이식 (재시도·시간측정·신뢰도 에스컬레이션·감사로그)
- [ ] **Skill 1 — 요구사항 구체화**
  - 입력: CR 원문 → P3 검색으로 유사 CR·관련 코드·관련 문서 조회
  - 컨텍스트 조립 → LLM → 구조화 요구사항 + 담당자 확인 질문 목록
- [ ] **Skill 2 — 영향도 분석 (신뢰도 기반 증거 종합)**
  - 신호 ①: `OracleConnector.get_dependencies()` — 문서화된 관계(희소함을 전제)
  - 신호 ②: `OracleConnector.find_related_by_naming()` — 명명 규칙(재현율 높음·정밀도 낮음)
  - 신호 ③: 폴리글랏 코드베이스(P2에서 인덱싱된 6개 저장소, 5개 언어) 검색 — 실제 사용 증거
  - LLM이 세 신호를 종합해 `ImpactCandidate`(신뢰도·근거유형·근거) 목록 생성
  - **필수 검증 케이스**: `EQUIPMENT_AUDIT_LOG`(딕셔너리엔 없고 코드 증거로만 발견)를
    실제로 후보에 포함시키는지, `PURCHASE_ORDER`/`WAREHOUSE_MASTER`(명명 규칙+코드
    증거로 발견되는 미문서화 관계)를 놓치지 않는지, `HR_ATTENDANCE_LOG` 같은 명명
    규칙 거짓양성을 낮은 신뢰도로 강등하거나 배제하는지
- [ ] TTL 캐싱 (Oracle 반복 조회), 검색 결과 하위 컷오프, 프롬프트 구조화

**DoD**: 두 Skill 모두 실제 LLM·커넥터를 호출하며 하드코딩 반환값이 0건. 캐시 히트율이
로그에 기록됨. Skill 2가 위 "필수 검증 케이스" 3건을 모두 통과함

**충족**: C9, C12

---

### P6. 검증 게이트 · 리포트 · 안전성

**작업**

- [ ] 게이트 엔진 이식, `gate_rules.yaml`을 사전분석 2단계(REQ·IMP) 규칙으로 재작성
- [ ] 게이트가 LLM을 호출하지 않음을 테스트로 보장
- [ ] 분석 리포트 생성 — 구조화 요구사항 + 영향 범위 + **유사사례 근거 인용**
- [ ] 민감정보 정규식 마스킹 (LLM 전달 전)
- [ ] 감사 로그 — 전 단계 입력·출력·판단 근거·게이트 결과 보존

**DoD**: 영향 테이블을 의도적으로 누락시킨 입력에서 게이트가 리포트 확정을 **차단**하는 것을 확인. 마스킹 단위테스트 통과

**충족**: C10, C13, C14

---

### P7. 평가 하네스 ★최우선

**결과보고서의 정량 근거를 산출하는 단계.** 여기서 나온 수치가 그대로 결과보고서에 들어간다.

**작업**

- [ ] **골든셋 구성** (C15) — CR 유형 3종 × 각 3건 이상, 정답 영향 테이블·프로그램·유사 CR 라벨링
  - [ ] **(신규 원칙, `docs/DATA-AI-STRATEGY.md` 검토 3)** 각 케이스는 아래 태그 중 최소
        하나를 명시적으로 가져야 한다 — 그렇지 않으면 코퍼스가 균질해 Ablation이 노이즈만
        측정할 위험이 있다(TO-DO §10 "Ablation 신뢰성" 리스크와 동일 문제의 구체화)

    | 태그 | 의미 |
    |---|---|
    | `bm25-favorable` | 질의·정답이 동일 식별자(테이블명·CR번호) 공유 |
    | `dense-favorable` | 질의·정답의 표현이 다름(동의어·바꿔쓰기) |
    | `rerank-critical` | 상위 후보들이 서로 매우 유사해 재정렬이 필요 |

  - [ ] `202609-N00005`(숨은 의존성 `EQUIPMENT_AUDIT_LOG`, `data/mock/cr_resolutions.json`)를
        Skill 2(영향도 분석)의 **필수 골든 케이스**로 포함 — Oracle 딕셔너리 단독 조회로는
        놓치고 코드 검색을 병행해야 잡히는 사례를 실제로 통과하는지가 C9의 진짜 DoD
- [ ] **검색 Ablation 측정** — `eval/retrieval_ablation.py`

  | 모드 | Recall@5 | 비고 |
  |---|---|---|
  | Dense-only | — | 기본 구조 |
  | Hybrid (BM25+Dense RRF) | — | C6 효과 |
  | Hybrid + Rerank | — | C8 효과 |

- [ ] **게이트 규칙 단위테스트** — 누락 차단의 100% 재현성 확인
- [ ] **E2E 시간 측정** — CR 접수 ~ 리포트 검수 완료까지
- [ ] **영향 범위 누락률** — 골든셋 대비 누락 건 ÷ 실제 영향 건. 정답(실제 영향)은
      `CRResolution`(`data/mock/cr_resolutions.json`, PRD `DR-007`)에서 가져온다 — 임의로
      "정답"을 새로 정의하지 않는다
- [ ] **리포트 채택률** — HITL 무수정 승인 비율
- [ ] 측정 결과를 `docs/measurements/`에 재현 가능한 형태로 보존

**DoD**: 결과보고서 §정량적 성과지표 표의 "개선 후" 열과 §성능 개선 포인트 표를 채울 수 있는 수치가 전부 산출됨

**충족**: C15

---

### P8. FastAPI + 프론트엔드

**작업**

- [ ] FastAPI 서버 — CR 접수, 분석 실행, 상태 조회, HITL 승인/반려 엔드포인트
- [ ] 간단한 프론트 — CR 입력 → 유사사례 → 영향도 → 리포트 초안 → HITL 승인/반려 화면
- [ ] 게이트 차단 시 미충족 항목 표시
- [ ] 판단 근거(참조 CR·테이블·코드) 화면 노출

**DoD**: 브라우저에서 CR 하나를 끝까지 처리하는 흐름이 동작하고, 결과보고서에 넣을 화면 캡처를 확보

---

### P9. 자기개선 루프

**작업**

- [ ] 검수 완료된 분석 실적을 이력 저장소에 구조화 저장
- [ ] 이력 풀을 벡터 컬렉션에 재색인
- [ ] HITL 승인/반려 피드백 축적 (Reranker 개선 데이터)
- [ ] 이력 축적 전/후 검색 품질 재측정

**DoD**: 이력 추가 후 재색인하여 Recall이 변화하는 것을 수치로 제시

**충족**: C11

---

### P10. 문서화 및 결과보고서 완성

**작업**

- [ ] `docs/architecture.md` — 시스템 블록 다이어그램 (Mermaid) + 데이터 흐름·구성요소·외부 연계 설명
- [ ] **`docs/결과보고서.md`의 `TBD` 전량 채우기** (§9 대응표 참조)
- [ ] 소스코드 설명 — 최종 디렉터리 구조와 모듈별 역할
- [ ] 활용 가능 수준 정의 (PoC / 내부 사용 가능 / 전사 확산 가능)
- [ ] 목업 데이터 기반 측정임을 명시하고, 사내망 실측 계획을 함께 기재

**DoD**: 결과보고서에 `TBD`가 0건

---

## 7. 기존 저장소 선별 이식 목록

기존 저장소 `kdkim2000/ai-pro-agent`는 **인프라 계층은 실제로 구현되어 있고, 지능 계층은 비어 있다.** `src/skills/` 8개 중 7개가 `"[T3-N 구현 예정]"` 같은 하드코딩 값을 반환하며 LLM·커넥터를 전혀 호출하지 않는다.

### ✅ 그대로 이식

| 대상 | 내용 |
|---|---|
| `src/gate/{engine,loader,validator,reporter}.py` | 11종 check_type 완비, mtime 핫리로드 — **C10 대부분 확보** |
| `src/skills/base.py` | 재시도 + 시간측정 + 신뢰도 에스컬레이션 + 감사로그 — **C4·C14 상당부분 확보** |
| `src/agent/{state,router,nodes}.py` | AgentState 스키마, CR 유형 3분기 라우팅 |
| `src/connectors/{base,factory,mock}` | ABC + 팩토리 + 목업 |
| `src/utils/{logger,error_handler,metrics}.py` | 구조화 로깅·오류처리·지표 |
| `T2-1` 브랜치 `src/rag/{chunker,collector,preprocessor}.py` | 청킹 3종 실제 구현 — **C5 확보** |

### 🔧 개조 이식

| 대상 | 개조 내용 |
|---|---|
| `src/agent/workflow.py` | 13노드 → 사전분석 7~8노드로 축소 + 결함 수정 |
| `src/llm/aiPro_client.py` · `embedding_client.py` | Provider 추상화 체계로 편입 (형제로 mock/openai/claude 추가) |
| `src/vectordb/febrix_client.py` | 사내 전용이므로 인터페이스 뒤로. PoC 기본은 로컬 스토어 |
| `config/gate_rules.yaml` | 24규칙 8단계 → 사전분석 2단계(REQ·IMP) 규칙으로 재작성 |

### ❌ 이식하지 않음

`src/agent/scaffold.py` (구버전 4노드 프로토타입) · `s03`~`s06`·`s08` 스킬 (범위 밖) · `src/connectors/{jsm,master}_client.py` (등록 단계 = 범위 밖)

### 🆕 신규 개발

`src/rag/bm25.py` · `hybrid.py` · `reranker.py` · `s01`/`s02` 실제 로직 · `eval/` 전체 · `src/api/` · `data/mock` · `data/golden` · 설정 로더

### ⚠️ 이식 시 반드시 고칠 결함

아래 결함은 그대로 옮기면 안 되며, 동시에 결과보고서의 서술 소재가 된다.

1. **HITL 이중 중단** — `interrupt_before=[...]`와 노드 내부 `interrupt()`가 동시에 걸려 있어 중단점마다 resume이 두 번 필요하다. 한 방식으로 통일한다.
2. **HITL 무한 자기루프** — `waiting` 상태가 자기 자신으로 되돌아오는데 `step_count`가 증가하지 않는다. `MAX_STEPS` 가드가 HITL 엣지에 적용되지 않아 무한 루프가 가능하다.
3. **게이트 탈출구 없음** — `max_gate_attempts: 3`이 설정에만 있고 구현되지 않아 `gate_check ⇄ hitl_gate`가 영구 순환할 수 있다. 강제 에스컬레이션 경로를 추가한다.
4. **`config.yaml` 미배선** — 어떤 파이썬 파일도 이 파일을 읽지 않는다. `MAX_STEPS`는 코드에 25로 하드코딩되어 설정의 20과 불일치하고, `${VAR}` 치환기도 `load_dotenv()` 호출도 없다. **C12 이행을 위해 P0에서 설정 로더를 만들고 전 모듈을 배선하는 것이 최우선.**
5. **청킹 결함 3건**
   - `ast.walk`가 top-level만 순회하지 않아 클래스와 그 메서드가 중복 청크로 생성된다
   - 최대 길이를 초과한 함수는 재분할되면서 `symbol`·`lineno` 메타데이터를 잃는다
   - 전처리가 HTML 태그를 모두 제거하기 때문에 Confluence 문서에서 **헤딩 분할이 영영 발동하지 않고** 고정 크기 분할로 떨어진다 (단위테스트가 이미 `##`가 있는 Markdown을 입력해 이 문제를 가리고 있다)

---

## 8. 평가기준 매핑

### 세부 평가 기준

| 평가기준 | 세부 항목 | 충족 근거 | Phase |
|---|---|---|---|
| **§1 과제 정의** | 문제를 명확히 파악하고 적절한 해결방법을 제시 | 과제계획서 P1~P3 + E2E 7단계 → 결과보고서 §현업 문제 정의 | (문서) |
| | Pain point 해결 여부 평가에 적절한 성과지표 설정 | 지표 4종을 **실제 측정 가능하게 구현** | **P7** |
| **§2 과제 완성도** | 제안 내용이 충실하게 구현 | **C1~C15 전량 이행** | P0~P9 |
| | 결과물의 완성도 | E2E 완주 + 동작 증빙 + 테스트 통과 | P4·P7·P8 |
| **§3 기술 활용도** | 사용 기술에 대한 충분한 이해 | BM25 자체구현·RRF 수식·AST 청킹·확정 규칙 설계 근거 서술 | **P3** |
| | 목적 달성에 적합한 기술 선택 | 기술별 선택 근거 + 검토한 대안 대비 비교 (Fine-tuning 대비 RAG, Chain 대비 LangGraph) | P3·P4 |
| | 품질 향상을 위한 최적화의 효과 | **Ablation 비교표 + 게이트 재현성 + 캐시/토큰 절감 수치** | **P7** |

### 제한 사항 회피

| 제한 사항 | 회피 근거 |
|---|---|
| 1. 회사 사업 영역과 동떨어진 주제 | 중공업IT파트 실무, 연 2,615건 CR 처리 환경. 대상 시스템 전부 실제 운영 환경 |
| 2. **AI시스템에 단순 연결하여 호출한 결과를 그대로 사용** | **C7 순수 Python BM25 자체 구현** · **C6 가중 RRF 융합** · **C8 Reranker 3단 fallback** · **C10 LLM을 호출하지 않는 확정 규칙 게이트** — 프롬프트 엔지니어링이 아닌 검색·검증 알고리즘 직접 구현 |
| 3. 노코드 개발이나 솔루션 활용 | 전량 Python 직접 구현. 노코드 도구 미사용 |
| 4. 단일 오픈소스 프로젝트를 그대로 제출 | LangGraph는 오케스트레이션 프레임워크로만 사용. 검색 파이프라인·게이트 엔진·Skill 로직·평가 하네스는 전부 자체 개발 |

---

## 9. 결과보고서 TBD ↔ Phase 대응

| 결과보고서 미완 항목 | 산출 경로 | Phase |
|---|---|---|
| 제안 사항 달성 내역 | C1~C15 체크리스트 최종 상태 | P10 |
| 제안 사항 미달성/변경 내역 | 미이행 항목과 사유 정리 | P10 |
| 제안 사항 초과 달성 (Optional) | 추가 Skill 또는 범위 외 개선 사항 | P10 |
| 과제 수행 결과 §개요 | P1~P3 개선 수준 요약 | P10 |
| 문제 해결 방법 §구현 범위 | 실제 구현된 단계 명시 | P10 |
| **정량적 성과지표 — 개선 후 실측 4종** | **평가 하네스 실행 결과** | **P7** |
| 정성적 성과지표 (Optional) | HITL 피드백 로그 | P9 |
| 주요 기능 — 작동 조건·입출력·가치 | 실제 구현 기준 구체화 | P5·P8 |
| 사용된 AI 기술 — 모델·버전·설정값 | 실제 사용 모델과 튜닝된 파라미터 | P3·P5 |
| **성능 개선 포인트 — 개선 전/후/정도** | **Ablation 비교표 (Dense-only vs Hybrid vs +Rerank)** | **P7** |
| **시스템 동작 증빙** | **UI 화면 캡처 + 감사 로그 + E2E 실행 기록** | **P8** |
| 시스템 구조 설명 | 블록 다이어그램 (Mermaid) | P10 |
| 소스코드 설명 | 최종 디렉터리 구조와 모듈별 역할 | P10 |

---

## 10. 리스크와 대응

| 리스크 | 영향 | 대응 |
|---|---|---|
| **Ablation 신뢰성** — 해시 기반 Mock 임베딩으로는 Hybrid > Dense 우위를 보일 수 없음, 코퍼스가 균질해 노이즈만 측정할 위험(`docs/DATA-AI-STRATEGY.md` 검토 3) | 평가기준 §3의 핵심 근거가 약해짐 | 로컬 `sentence-transformers` 다국어 모델을 기본으로 사용. 다운로드 실패 시 OpenAI 임베딩 대안. 둘 다 불가하면 **측정 조건을 결과보고서에 명시**하고 상대 비교만 서술. 골든셋은 P7의 `bm25-favorable`/`dense-favorable`/`rerank-critical` 태그 원칙을 따른다 |
| Cross-encoder 모델 미다운로드 | C8 미이행 | **3단 fallback 자체가 대응책**이며, fallback이 동작하는 것 자체가 설계 근거가 됨 |
| 목업 데이터의 한계 | 정량 수치의 대표성 부족 | 과제계획서가 이미 "1단계 PoC 검증 → 사내망 실측·확정" 2단계로 서술. 결과보고서에 동일 논리로 기재하고 측정 조건을 투명하게 밝힘 |
| 한국어 형태소 분석기 미가용 | BM25 품질 저하 | n-gram 기반 토크나이저 fallback 구현 (C7의 "라이브러리 미가용 대비" 설계와 일치) |
| 범위 초과 | 2 Skill 완성도 저하 | **2 Skill 완성이 최우선**. 추가 Skill은 P10 이후 여력이 있을 때만 착수 |
| LLM 키 미확보 | E2E 검증 불가 | Provider 추상화의 Mock으로 파이프라인을 완주시키고, 키 확보 시 교체만으로 실측 |
| **Java AST 파서 사내망 미설치**(`javalang`/`tree-sitter-java`) | C5 핵심 청킹 전략 무력화 | P2 착수 시 최우선 검증. 실패 시 Java도 구조적 fallback으로 강등 — "AST 청킹 가능 언어가 사실상 없다"는 발견 자체를 결과보고서에 정직하게 기재 |
| **Oracle 메타데이터 API/MCP가 아직 없음**(간접 접근 전제, CO-010) — **확정: 별도 프로젝트가 구축** | Skill 2가 소비할 실제 인터페이스가 부재 — PoC는 Mock으로 대체 가능하나 사내망 실측 단계에서 병목 | 본 과제는 `docs/DATA-GUIDE.md` §4의 **API 계약 명세**(엔드포인트·요청/응답 스키마)를 산출물로 인도. 실제 구축은 별도 프로젝트 담당(2026-08-16 확정) |
| Confluence MCP는 이 세션 내 접속 불가 — **확정** | P2~P7이 순수 목업으로 검증 | CO-005 유지. 실제 사내 참조 문서(Confluence MCP Tools 가이드)를 확인해 목업을 REST가 아닌 실제 MCP tool 계약(searchContent/getPageByID/getChild/getSpaceInfoAll)으로 재설계 완료(2026-08-16) |

---

## 진행 상태

| Phase | 상태 | 완료일 |
|---|---|---|
| P0 부트스트랩 | ✅ 완료 | 2026-08-16 |
| P1 도메인·목업 | ✅ 완료 | 2026-08-16 |
| P2 인덱싱 | ⬜ 대기 | |
| P3 검색 ★ | ⬜ 대기 | |
| P4 워크플로우 | ⬜ 대기 | |
| P5 Skill 2종 | ⬜ 대기 | |
| P6 게이트·리포트 | ⬜ 대기 | |
| P7 평가 하네스 ★ | ⬜ 대기 | |
| P8 UI | ⬜ 대기 | |
| P9 자기개선 루프 | ⬜ 대기 | |
| P10 문서화 | ⬜ 대기 | |
