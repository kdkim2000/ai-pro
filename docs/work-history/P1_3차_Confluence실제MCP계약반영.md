# P1 3차 — Confluence 실제 MCP 계약 반영 작업이력

- 일자: 2026-08-16
- 브랜치: `P1`
- 트리거: 사용자 지시 — "confluence 참조 문서를 지금 참조 하라"

## 무엇을 확인했는가

Playwright MCP로 사용자가 공유한 ProjectView 위키 페이지("Confluence MCP Tools — AI
활용 가이드")를 열람했다(세션이 한 차례 자동 로그아웃되어 재접속 후 확인).

핵심 발견 — **1차 `docs/DATA-GUIDE.md` 설계(REST API 기반 수집 절차)가 틀린 전제였다.**
사내 규정: "MCP 전용 — 직접 REST API 호출 금지." Confluence는 `mcp__confluence-mcp__`
접두사의 13개 tool로만 접근 가능하며, 문서 §4.1이 RAG 동기화 표준 절차를 이미
제시하고 있다:

1. `getSpaceInfoAll` → 동기화 대상 스페이스 확인
2. `searchContent`(CQL: `lastmodified > now('-30d')`) → 변경된 페이지 식별
3. `getPageByID`(expand: `body.storage,version`) → 콘텐츠 + 버전 페치
4. HTML → Markdown 변환 + Credential 마스킹
5. 마스터 인덱스 갱신

이것은 **배치 동기화**이며, P2가 이미 전제한 "사전 색인 + 주기적 갱신" 아키텍처와
정확히 일치한다 — 이번 확인은 P2 설계를 바꾸지 않고 **검증**했다.

## 실제 반영

1. **`src/connectors/base.py::ConfluenceConnector` 전면 재설계** — 기존
   `search_docs`/`list_pages`(REST 흉내)를 폐기하고 `search_content`(CQL)·
   `get_page_by_id`·`get_child`·`get_space_info_all` 4개로 교체. 각각 실제 MCP tool
   `searchContent`/`getPageByID`/`getChild`/`getSpaceInfoAll`에 대응.
2. **`data/mock/confluence/_metadata.json` 신규** — 실제 `getPageByID` 응답이 담는
   `id`·`version`·`created_by`·`created_date`·`last_modified`·`labels`를 흉내낸
   사이드카. 기존 3개 문서 + 노이즈 문서 2건(HR·재무) 메타데이터 포함.
3. **노이즈 Confluence 문서 2건 추가** — `인사_휴가_신청_매뉴얼.md`,
   `재무_정산_처리_가이드.md`. `docs/DATA-AI-STRATEGY.md` 검토 6이 약속했던
   "무관 도메인 노이즈 문서"를 이번에 실제로 채웠다.
4. **`ConfluenceMockConnector` 재작성** — CQL 전체 문법이 아니라 참조 문서가 예시로
   든 사용 패턴의 부분집합(`space =`, `title ~`, `label =`, `creator =`,
   `lastmodified > now('-Nd')`, `ORDER BY`)을 정규식 기반으로 지원.
5. **테스트 8건 추가** — space/title/label 필터링, **"최근 30일 변경분만 동기화"
   시나리오에서 노이즈 문서가 `last_modified` 기준으로 자연스럽게 제외되는지**
   (`test_search_content_recent_changes_excludes_noise_docs`), `get_page_by_id`
   본문·버전 조회, `get_space_info_all`이 권한과 무관하게 전체 스페이스 반환,
   `get_child`가 평면 목업에서는 빈 목록 반환.

## 검증

```
pytest -v
51 passed in 0.49s
```

가장 의미 있는 테스트는 `test_search_content_recent_changes_excludes_noise_docs`다 —
실제 `date.today()` 기준 wall-clock 계산으로 "최근 30일" CQL 조건을 평가하며, 노이즈
문서(2026-06-01, 2026-07-01 작성)가 오래되어 자동으로 제외되고 도메인 문서
(2026-07~08월 수정)만 남는 것을 확인한다 — 이것이 실제 CQL의 `lastmodified` 필터가
동작하는 방식과 동일하다.

## 문서 갱신

- `docs/ARCHITECTURE.md`: `AD-017`(Confluence MCP 전용·배치 동기화 패턴) 신규.
  ADR 16건 → 17건, v0.4.
- `docs/DATA-GUIDE.md` §3: REST 기반 절차를 전량 삭제하고 실제 MCP tool 기반 절차로
  재작성. RAG 동기화 5단계 절차, 필드 매핑표, 검증 스크립트 갱신.
- `docs/PRD.md`: `IR-003`(Confluence, MCP 전용) 서술 갱신.
- `docs/DATA-AI-STRATEGY.md`: "3차 검토" 대분류 신규, "사용자 확정 사항" 절의
  Confluence 항목을 구체적 발견 내용으로 갱신.
- `docs/TO-DO.md`: P1 체크리스트에 3차 반영 내역 기록, 리스크 표 갱신.
- `CLAUDE.md`: 맥락 ⑤에 구체적 발견 내용 반영, ADR 건수 17건으로 갱신.

## 다음 Phase로 넘기는 것

- P2(인덱싱)가 실제로 이 4개 메서드를 사용해 Confluence 문서를 색인할 때, 참조 문서
  §4.1의 5단계 절차(스페이스 확인 → CQL 검색 → 페이지 조회 → 변환 → 인덱스 갱신)를
  그대로 구현 순서로 삼는다.
- 실 연동 시 Rate limit(동시 5개, 429 backoff)을 반드시 구현체에 반영한다.
- CQL 부분집합 파서는 목업 전용이다 — 실 연동 시에는 실제 MCP tool이 CQL 전체 문법을
  처리하므로 우리 쪽 파서는 필요 없어진다(이 부분은 목업에만 존재하는 코드임을
  향후 세션이 인지해야 한다).
