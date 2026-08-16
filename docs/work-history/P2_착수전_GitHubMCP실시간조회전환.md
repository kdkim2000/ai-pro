# P2 착수 전 — GitHub 코드는 사전 색인하지 않는다: GitHub MCP 실시간 조회로 전환

- 일자: 2026-08-16
- 브랜치: `P1`
- 트리거: 사용자 지시 — "여전히 고민인 부분은 Repository의 소스코드가 방대한데 이것을
  RAG로 구성하는 것이 타당한가. 100개 저장소 전체 다운로드는 매우 비효율적이며 약
  2만여 개 화면의 소스를 DB로 구성하기 쉽지 않다. GitHub MCP 등을 활용할 수 있는
  방법을 검토하라. 다만 RAG는 여전히 유용한 주제 중 하나이니, 다른 내용(CR 이력·
  Confluence)은 RAG를 활용하고 GitHub 내용은 MCP를 활용하는 방안을 검토하라." + 참조
  wiki 링크(ProjectView "08. github MCP" 페이지)

## 무엇을 확인했는가

Playwright로 사용자가 공유한 ProjectView 위키 페이지("GitHub MCP Tools — AI 활용
가이드")를 열람했다(세션이 한 차례 자동 로그아웃되어 재접속 후 확인 — 3차 검토 때의
Confluence MCP 확인과 같은 패턴). 핵심 발견:

- `mcp__github__` 접두사, 약 77개 tool(Issues 12·PR 13·Reviews 5·Repositories 16·
  Workflows 14·Discussions 4·Notifications 6·Users/Orgs 5·Code Search 1·Gists 3).
- **`search_code`**가 "GitHub 전체 코드 검색"을 1급 tool로 제공 — 사전 색인이 아니라
  GitHub 자신의 라이브 색인을 그대로 조회한다.
- `get_file_contents`(파일/디렉터리 실시간 조회), `search_repositories`(저장소
  검색), `list_commits`/`get_commit`(커밋 이력·상세)도 확인.
- 사내 GitHub(`code.sdsdev.co.kr`)는 `owner="shici"`로 접근.

## 재검토 — AD-018 절충안을 대체

직전 라운드(AD-018)는 "코드도 로컬에 사전 색인하되 BM25를 주력으로 삼는다"는
절충안이었다. 이번 문제 제기는 그 절충안도 여전히 "100개 저장소를 로컬로 옮겨야
한다"는 전제를 깔고 있음을 지적했다. GitHub MCP가 이미 라이브 검색을 제공한다는
사실을 확인한 이상, **그 전제 자체를 제거**하는 것이 더 나은 해법이다 — 로컬
다운로드·재임베딩·신선도 관리가 전부 불필요해진다.

**제한사항 2번과의 관계**: `search_code` 원시 결과를 그대로 쓰면 "단순 API 호출
결과 그대로 사용"에 저촉된다. 이를 피하기 위해 2단계 파이프라인으로 구성했다 —
1단계(`search_code`)는 후보 생성(recall)일 뿐이고, 2단계에서 자체 구현 BM25/Dense/
RRF/Reranker를 그 후보 집합(수십 건)에 재적용해 최종 순위를 결정한다. C6·C7·C8
요구는 "사전 색인 코퍼스"가 아니라 "라이브 후보"에 적용되는 형태로 유지된다.

## 실제 반영

### 코드

- `src/connectors/base.py::GitHubConnector` 전면 재설계 — 기존
  `search_code`/`list_files`/`read_file`/`list_repos`를 폐기하고 실제 MCP tool
  5개(`search_code`/`get_file_contents`/`search_repositories`/`list_commits`/
  `get_commit`)에 1:1 대응하는 메서드로 교체.
- `src/connectors/mock/github_mock.py` 전면 재작성 — 위 5개 메서드 구현.
  `search_code`는 결과에 `sha`(해시 기반)도 포함, `get_file_contents`는 path 유무에
  따라 문자열/디렉터리 목록을 반환, `search_repositories`는 파일 경로·내용까지
  검색해 스코핑을 지원.
- `data/mock/commits.json` 신규 — `list_commits`/`get_commit`용 커밋 이력 픽스처
  10건. **CR-2609-005 커밋은 `repos: ["repo-client-pb", "repo-desktop-cpp"]`로 두
  저장소에 걸쳐 있다** — "사전 분석에서 예상 못한 EQUIPMENT_AUDIT_LOG 영향이 실제
  커밋의 변경 파일 목록에서도 드러난다"는 것을 고정 테스트로 증명.
- `tests/test_connectors.py::TestGitHubMockConnector` 재작성 — 9개 테스트(스코핑,
  디렉터리/파일 조회, 숨은 의존성 발견, 커밋 필터링, 두 저장소 커밋 등).

### 문서

- `docs/ARCHITECTURE.md`: **AD-019** 신규(ADR 18건 → 19건, v0.6). §7 기각 대안 2건,
  §8 추적성 3건 추가.
- `docs/DATA-AI-STRATEGY.md`: "5차 검토" 신규.
- `docs/PRD.md`: `IR-002`를 REST에서 GitHub MCP 전용으로 갱신(IR-003 Confluence
  갱신과 동일 패턴).
- `docs/DATA-GUIDE.md` §2: 전면 재작성 — "저장소 다운로드 절차" 폐기, "GitHub MCP
  실시간 조회 절차"로 교체.
- `config/config.yaml`: `vectordb.collections.github_code` 제거, `rag.github_live`
  절 신설(스코핑 상한 10·후보 수 30·BM25/Dense 0.5/0.5).
- `docs/TO-DO.md`: P2 범위를 2개 컬렉션(CR 이력·Confluence)으로 축소, P3에 GitHub
  라이브 파이프라인 작업 항목 추가, C5·§0 리스크 행 갱신.
- `CLAUDE.md`: 맥락 ⑤에 추가 재검토 단락, ADR 건수 19건 갱신.

## 검증

```
.venv/Scripts/python.exe -m pytest -q
54 passed in 0.59s
```

GitHub 커넥터 테스트가 5개(구 인터페이스)→9개(신 인터페이스)로 늘고, 전체 51→54개로
증가했다. 기존 "숨은 의존성 발견"·"미문서화 관계 확인" 테스트는 새 인터페이스에서도
그대로 통과하도록 유지했다.

## 다음 Phase로 넘기는 것

- P2는 이제 두드림·Confluence 2개 컬렉션만 사전 색인한다.
- P3에서 BM25/Dense/RRF/Reranker를 구현할 때 GitHub 경로(라이브 후보 재순위화)와
  두드림/Confluence 경로(사전 색인 검색)가 같은 재순위화 로직을 공유하도록 설계한다 —
  중복 구현 없이 "후보 집합을 어떻게 얻는가"만 다르게 한다.
- P7 골든셋에 GitHub 경로의 E2E(스코핑 → search_code → 재순위화 → get_file_contents)
  케이스를 최소 1건 포함한다.
- **여전히 미결정**: `P1` 브랜치를 계속 쓸지 `main`으로 머지할지 — 이번에도 판단하지
  않았다. P2 착수 직전에 다시 확인이 필요하다.
