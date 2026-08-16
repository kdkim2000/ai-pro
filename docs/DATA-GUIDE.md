# 데이터 가이드 — 목업 → 실데이터 전환

> 목적: `data/mock/`이 정의한 스키마와 **동일한 형식으로** 사내 4개 시스템(두드림·GitHub
> Enterprise·Confluence·Oracle 19c)에서 실데이터를 내려받는 절차를 명시한다. 이 문서의
> 형식을 지키면 **코드를 고치지 않고 데이터 폴더만 교체**해도 파이프라인이 동작한다
> (`docs/PRD.md` QR-006 이식성, `docs/ARCHITECTURE.md` 원칙 P5).

## 이 문서를 읽기 전에 알아야 할 것

- **개발 환경은 사내 시스템에 접근할 수 없다**(`docs/PRD.md` CO-005). 따라서 아래 필드명·API
  경로 중 두드림·GitHub Enterprise·Confluence의 구체적인 스펙은 **템플릿/예시**이며, 실제
  연동 시점에 사내 시스템 문서로 반드시 재확인해야 한다.
- **추측한 필드를 검증 없이 스키마에 넣지 않는다.** 상류 저장소(`kdkim2000/ai-pro-agent`)의
  T2-1 작업이력은 두드림 CR에 `affected_systems`·`tags`·`actual_hours`·`estimated_hours`
  필드가 있다고 가정했다가, 실제로는 두드림이 관리하지 않는 필드였음이 드러난 사례를
  남겼다(`CLAUDE.md` 참조). 이 문서의 필드 매핑표는 그 실수를 반복하지 않기 위해 "확인 필요"
  항목을 명시적으로 표시한다.
- Oracle 19c만은 예외다 — `ALL_TAB_COLUMNS`·`ALL_CONSTRAINTS`는 Oracle 표준 딕셔너리 뷰이므로
  SQL 자체는 신뢰할 수 있다. 다만 실제 스키마 소유자(owner)와 테이블 목록은 확인이 필요하다.

## 공통 원칙

1. **파일 경로와 스키마는 고정한다.** 실데이터는 `data/mock/`과 동일한 파일명·JSON 구조로
   `data/real/`(gitignore 대상, 민감 데이터 보관용)에 둔다. 커넥터의 Mock 구현체가 읽는
   경로를 `data/mock/`에서 `data/real/`로 바꾸는 것만으로 실데이터 연동이 완성되도록 한다
   — 이것이 이 가이드가 존재하는 이유다.
2. **스키마는 Pydantic 모델을 1차 소스로 삼는다.** JSON 필드는 `src/models/`의 클래스와
   1:1 대응해야 한다. 필드를 추가하고 싶으면 먼저 모델을 바꾸고, 그다음 이 가이드와
   목업 데이터를 함께 갱신한다 — 순서를 반대로 하지 않는다.
3. **가져온 실데이터는 반드시 검증한다.** 아래 각 절의 "검증" 항목대로 Pydantic 모델에
   통과시켜 본 뒤에만 사용한다.
4. **민감정보는 반입 시점에 마스킹한다.** 요청자 사번, 접속 토큰, 개인 연락처 등은
   `docs/PRD.md` SR-001 마스킹 정책을 실데이터 export 스크립트에도 동일하게 적용한다 —
   "일단 가져온 뒤 나중에 마스킹"하지 않는다.

---

## 1. 두드림 → `cr_history.json`

> **2026-08-16 전면 재작성 — 필드 확정.** 사용자가 두드림이 실제로 관리하는 20개
> 필드 전체와 요청ID 채번 규칙을 확정해줬다. Confluence·GitHub MCP 계약 확정과 동일한
> 성격의 갱신이다 — 아래는 더 이상 "가정"·"템플릿"이 아니라 **확정된 스키마**다.

### 요청ID(cr_id) 채번 규칙

`YYYYMM` (6자리) + `-N` + 시리얼(5자리 zero-padded). 예: `202607-N00001`. 시리얼은
두드림 전체 시스템 기준으로 매월 새로 시작하는 일련번호다 — 본 과제의 표본(월 12건)은
실제 두드림의 월간 발생량(과제계획서 기준 연 약 2,615건 ≈ 월 218건)에서 추린 대표
표본이므로, 실 연동 시 시리얼 값 자체가 연속적이지 않을 수 있다.

### 대상 스키마 (`src/models/cr.py::CRInfo`, 20개 필드)

| 필드(원본 두드림 필드명) | 우리 스키마 필드 | 타입 | 설명 |
|---|---|---|---|
| 요청ID | `cr_id` | str | `YYYYMM-N00000` 형식 |
| 시스템 | `system_name` | str | 예: 자재관리시스템 |
| 서브시스템 | `subsystem_name` | str | 예: 자재입출고관리 |
| 화면ID | `screen_id` | str | 예: `MAT-1001` |
| 화면명 | `screen_name` | str | 예: 자재 입출고 현황 조회 |
| 요청제목 | `title` | str | |
| 요청내용 | `description` | str | |
| 조치계획 | `action_plan` | str \| null | 접수 상태에서는 아직 없음(null) |
| 조치결과 | `action_result` | str \| null | 완료 상태에서만 채워짐 |
| 요청상태 | `status` | str | 접수 / 진행중 / 완료 |
| 요청유형 | `cr_type` | `new_dev`\|`feature_change`\|`db_change` | **두드림 원본에 실제로 존재하는 필드였다** — 1차 설계 때 "파생 규칙이 필요할 것"으로 가정했던 것은 틀린 전제였다 |
| MSP등록일시 | `msp_registered_at` | str (ISO 8601) | 외부 포털(MSP) 최초 등록 시각 |
| 신청자 | `requester` | str | 개인정보 마스킹 대상(SR-001) |
| 신청부서 | `requester_dept` | str | |
| 요청일시 | `requested_at` | str (ISO 8601) | 두드림 정식 요청 제출 시각 |
| 접수일시 | `received_at` | str (ISO 8601) | 담당팀 접수 시각 — `get_recent_crs`의 정렬 기준 |
| 담당자 | `assignee` | str \| null | 접수 상태에서는 아직 없음(null) |
| PI담당자 | `pi_assignee` | str \| null | |
| CI담당자 | `ci_assignee` | str \| null | |
| 조치완료일시 | `resolved_at` | str (ISO 8601) \| null | 완료 상태에서만 채워짐 |

### 수집 절차

1. 두드림 API 또는 읽기 전용 DB 뷰에서 최근 N개월 CR 목록을 조회한다. 예시:
   `GET /api/v1/change-requests?since=2026-01-01&status=all`
2. 위 매핑표대로 필드를 그대로 옮긴다 — `cr_type`은 이제 파생이 아니라 원본 "요청유형"
   필드를 직접 사용한다.
3. `data/real/cr_history.json`으로 저장한다.

### 검증

```bash
python -c "
import json
from src.models.cr import CRInfo
data = json.load(open('data/real/cr_history.json', encoding='utf-8'))
crs = [CRInfo(**item) for item in data]
print(f'{len(crs)}건 검증 통과')
"
```

---

## 2. GitHub Enterprise → GitHub MCP 실시간 조회 (사전 색인 없음)

> **2026-08-16 전면 재작성**: 사용자가 "100개 저장소·2만여 화면을 로컬에 다운로드해
> RAG를 구성하는 것은 매우 비효율적"이라고 재문제제기했고, 사용자가 제공한 실제 사내
> 참조 문서("GitHub MCP Tools — AI 활용 가이드")를 확인한 결과 GitHub MCP
> (`mcp__github__` 접두사, 약 77개 tool)가 `search_code`(GitHub 전체 라이브 코드
> 검색)와 `get_file_contents`(실시간 파일 조회)를 이미 제공하고 있음을 확인했다.
> **1차 설계(§2의 이전 버전 — 저장소를 다운로드해 사전 색인)는 틀린 전제였다** —
> Confluence가 REST가 아니라 MCP 전용이었던 것과 같은 종류의 재검토다
> (`ARCHITECTURE.md` AD-019, `docs/DATA-AI-STRATEGY.md` 5차 검토).

실제 운영 코드베이스는 **Python이 아니다.** X-Platform UI + Spring 1.0 Java + Oracle이
주력이고, SpringBoot·C++ Builder·Entera·PowerBuilder·.NET·classic ASP가 섞인 폴리글랏
저장소가 **Git 사용 시스템만 약 100개**다(Git 미사용 시스템은 PRD `CO-009`로 범위 제외).
개발인력 약 60명이 하루 수십 건 PR을 발생시키는 규모다.

### 사전 색인을 하지 않는 이유

두드림 CR 이력·Confluence 문서와 달리 코드는 변경 속도가 근본적으로 다르다
(`docs/DATA-AI-STRATEGY.md` 4차 검토). "100개 저장소를 로컬에 내려받아 주기적으로
재임베딩"하는 방식은 ① 다운로드·색인 구성 비용이 크고 ② 매 배치 주기 사이에 신선도가
깨진다. GitHub MCP의 `search_code`는 GitHub 자신의 라이브 색인을 그대로 조회하므로,
이 두 문제를 구조적으로 우회한다 — 우리가 별도로 색인을 만들고 유지할 필요가 없다.

### 실 연동 절차 (MCP tool 호출 — 사전 다운로드 아님)

Confluence(§3)와 마찬가지로 REST+PAT가 아니라 **GitHub MCP tool 호출**이 표준이다.
매 CR 분석마다 다음 순서로 호출한다 — 사전에 데이터를 옮겨오는 배치 작업이 아니라,
분석 시점마다 실행되는 **온라인 조회 절차**다.

1. **`search_repositories`(스코핑)** — CR 텍스트에 등장하는 시스템명·Oracle 테이블명
   (§4 명명규칙 신호)으로 질의해 관련 가능성이 높은 저장소 3~10개로 좁힌다. 100개
   전체를 매번 조회하지 않는다.
2. **`search_code`(1단계 — 라이브 후보 생성)** — 좁혀진 저장소를 대상으로 코드
   검색 구문(예: `"content:MATERIAL_STOCK language:Java"`)을 사용해 상위 20~50건의
   후보 스니펫을 가져온다(`config.yaml`의 `github_live.candidate_pool_size`).
3. **자체 재순위화(2단계)** — 이 후보 집합에 자체 구현 BM25 재점수화 + 즉석 Dense
   임베딩 + 가중 RRF + Cross-encoder Reranker(3단 fallback)를 적용해 최종 top-K를
   선정한다(C6~C8, `ARCHITECTURE.md` AD-019).
4. **`get_file_contents`(최종 확인)** — 최종 채택된 파일의 전체 내용을 다시 가져와
   리포트에 전체 맥락으로 포함한다.
5. **`list_commits`/`get_commit`(Ground Truth 역추적)** — §5의 "CR↔실제 영향 이력
   연계"에 직접 사용한다. 로컬 git 클론이 필요 없다.

### 언어별 재순위화 시 텍스트 처리 (사전 청킹이 아니라 즉석 처리)

`search_code`가 반환하는 스니펫은 이미 GitHub가 매칭한 파일 단위다 — P2가 사전에
언어별로 청킹해 두는 대상이 아니다. 2단계 재순위화 시 스니펫이 너무 길면(파일 전체)
아래 기준으로 즉석에서 함수/클래스 단위로 잘라 BM25/Dense 입력 단위를 만든다.

| 언어 | 처리 방식 |
|---|---|
| Java | AST 기반 함수·클래스 단위 (`javalang`, 가능 시) |
| PowerBuilder, Entera, classic ASP, C#(.NET), C++(Builder) | 구조적 fallback(함수/프로시저 키워드 정규식 또는 고정 크기) |

### Mock 대상 구조 (개발 환경 — GitHub MCP 접속 불가, `CO-005`)

`data/mock/codebase/<repo-이름>/` — `GitHubMockConnector`가 이 디렉터리를 스캔해
`search_code`/`get_file_contents`/`search_repositories` 호출을 흉내낸다. 최상위
디렉터리명이 곧 저장소명이다. 파일 확장자로 언어를 구분한다(`.java`=Java, `.cs`=C#/
.NET, `.cpp`/`.h`=C++Builder, `.asp`=classic ASP, `.txt`=PowerBuilder 텍스트 export
등). 언어 스택별 대표 저장소 6개(Java 레거시 코어·SpringBoot API·PowerBuilder
클라이언트·C++ Builder 데스크톱·classic ASP·.NET 유틸리티, `ARCHITECTURE.md`
AD-016)로 표본을 구성했다. `data/mock/commits.json`이 `list_commits`/`get_commit`용
커밋 이력 픽스처다.

### 검증

```bash
python -c "
import pathlib
files = list(pathlib.Path('data/mock/codebase').rglob('*'))
files = [f for f in files if f.is_file()]
repos = {f.relative_to('data/mock/codebase').parts[0] for f in files}
print(f'{len(files)}개 파일, {len(repos)}개 저장소 확인')
"
```

`GitHubMockConnector`의 5개 메서드(`search_code`/`get_file_contents`/
`search_repositories`/`list_commits`/`get_commit`)가 실제 MCP tool 5개와 1:1
대응하는지는 `tests/test_connectors.py::TestGitHubMockConnector`로 고정되어 있다.

---

## 3. Confluence → `confluence/*.md` + `_metadata.json`

> **2026-08-16 전면 재작성**: 사용자 확인 결과 이 개발 세션은 Confluence MCP에
> 접속할 수 없다(CO-005 유지). 대신 사용자가 제공한 실제 사내 참조 문서("Confluence
> MCP Tools — AI 활용 가이드", ProjectView 위키)를 근거로 목업을 **실제 MCP 계약에
> 맞춰** 재작성했다 — 상상이 아니라 실측 문서 기반이다.
>
> **핵심 사실**: Confluence는 REST API가 아니라 **MCP 전용**이다("직접 REST API 호출
> 금지 — MCP tool만 사용", 참조 문서 §5). `mcp__confluence-mcp__` 접두사의 13개
> tool을 제공하며, 이 중 RAG 동기화에 실제로 쓰이는 것은 4개
> (`searchContent`·`getPageByID`·`getChild`·`getSpaceInfoAll`)뿐이다. `src/connectors/
> base.py::ConfluenceConnector`가 정확히 이 4개를 반영하도록 재설계했다.

### 참조 문서가 제시하는 RAG 동기화 패턴 (그대로 채택)

참조 문서 §4.1이 이미 이 용도의 표준 절차를 제시하고 있다 — 새로 설계할 필요 없이
그대로 따른다:

1. `getSpaceInfoAll` → 동기화 대상 스페이스 확인
2. `searchContent`(CQL: `lastmodified > now('-30d')`) → 변경된 페이지 식별
3. `getPageByID`(expand: `body.storage,version`) → 페이지 콘텐츠 + 버전 페치
4. HTML → Markdown 변환 + Credential 마스킹(SR-001과 동일 원칙)
5. 마스터 인덱스 갱신(`version_number`, `last_modified`, `md_status`)

이것은 **배치 동기화**이지 매 질의마다 실시간으로 MCP를 호출하는 구조가 아니다 —
P2(인덱싱)가 이미 전제한 "사전 색인 + 주기적 갱신" 아키텍처와 정확히 일치한다.
검색 자체(Skill 1의 유사 사례 검색)는 사전 색인된 로컬 벡터 스토어를 대상으로 하고,
이 5단계 절차는 그 로컬 색인을 최신 상태로 유지하는 별도의 배치 작업이다.

### 대상 구조

`data/mock/confluence/<제목>.md` + `data/mock/confluence/_metadata.json`(id·
space_key·version·created_by·created_date·last_modified·labels). 목업이 두 파일로
나뉘는 이유: 실제 `getPageByID` 응답이 본문(`body.storage.value`)과 메타데이터
(`version`, `history`, `space`)를 함께 담기 때문에, 이를 흉내내려면 본문과 메타데이터를
둘 다 가진 구조가 필요하다.

### 수집 절차 (MCP tool 호출 — REST 아님)

1. `mcp__confluence-mcp__getSpaceInfoAll(limit=100, start=0)` 페이징 호출로 전체
   스페이스 목록을 확보한다. **사용자 권한과 무관하게 모든 스페이스가 반환**되므로
   (참조 문서 §5) 접근 가능 여부는 별도 확인이 필요하다.
2. 대상 스페이스를 선정한다. 1000페이지 전체를 색인하는 것은 비현실적이므로
   (`docs/DATA-AI-STRATEGY.md` 검토 6), 업무 연관 스페이스 우선순위를 문서화한다.
3. `mcp__confluence-mcp__searchContent(cql="space = '<SPACE>' AND lastmodified >
   now('-30d')", limit=100, start=0)`로 변경된 페이지를 식별한다(초기 색인 시에는
   기간 조건 없이 전체 조회, 이후 증분 갱신 시에만 기간 조건 사용).
4. 각 결과에 대해 `mcp__confluence-mcp__getPageByID(pageId, expand="body.storage,
   history,space,version")`로 본문을 가져온다. **Rate limit 주의** — 참조 문서 §5가
   명시한 대로 동시 호출 5개 권장, 429 응답 시 backoff.
5. 응답의 `body.storage.value`(HTML)를 Markdown으로 변환한다. **이때 순서가 중요하다**
   — `<h1>`~`<h3>` 태그를 먼저 `#`/`##`/`###` 마커로 바꾼 뒤 나머지 HTML 태그를
   제거한다. 순서를 반대로 하면 헤딩 마커가 사라져 P2의 헤딩 기반 청킹이 영영
   발동하지 않는다(`docs/ARCHITECTURE.md` AD-012, 상류 저장소의 실제 결함).
6. `제목.md` 파일과 메타데이터(`id`, `space_key`, `version`, `history`, `labels`)를
   `data/real/confluence/`에 저장한다(목업과 동일한 두 파일 구조).
7. 접속 정보·개인정보 등 민감정보를 마스킹한다(SR-001).

### 필드 매핑표

| Confluence MCP 응답 필드 | → | 목업 구조 |
|---|---|---|
| `id` | → | `_metadata.json`의 `id` |
| `title` | → | 파일명(`<title>.md`) + `_metadata.json`의 키 |
| `space.key` | → | `_metadata.json`의 `space_key` |
| `version.number` | → | `_metadata.json`의 `version` |
| `body.storage.value` (HTML → 변환) | → | `.md` 파일 본문 (Markdown, 헤딩 보존) |
| `history.createdBy`/`createdDate` | → | `_metadata.json`의 `created_by`/`created_date` |
| (라벨은 `getLabels`로 별도 조회) | → | `_metadata.json`의 `labels` |

### 검증

```bash
python -c "
import json, pathlib
meta = json.load(open('data/real/confluence/_metadata.json', encoding='utf-8'))
meta = {k: v for k, v in meta.items() if not k.startswith('_')}
for title in meta:
    path = pathlib.Path(f'data/real/confluence/{title}.md')
    assert path.exists(), f'{title}.md 파일 없음'
    assert path.read_text(encoding='utf-8').lstrip().startswith('#'), f'{title}: H1 헤딩 없음'
print(f'{len(meta)}개 페이지 검증 통과')
"
```

---

## 4. Oracle 메타데이터 → `oracle_schema.json`

> **2026-08-16 전면 재작성**: 운영 Oracle은 ExaData 통합 DB(약 2만 테이블)이며
> **직접 접속이 금지**되어 있다(간접 API/MCP 경유만 가능, PRD `CO-010`). 그리고
> 결정적으로 **물리적 FK를 쓰지 않는다** — 아래 §4(구 버전)에 있던 `ALL_CONSTRAINTS`
> 조회 절차는 실 환경에서 사실상 빈 결과를 반환한다. `docs/DATA-AI-STRATEGY.md`
> 검토 5·`docs/ARCHITECTURE.md` AD-015를 반영해 절차를 다시 썼다.

### 대상 스키마

`data/mock/oracle_schema.json`의 `tables.<TABLE_NAME>` 구조: `columns`(컬럼 목록),
`depends_on`/`referenced_by`(**"문서화된" 관계만** — 물리적 FK가 아니라 어딘가에 드물게
기록되어 우연히 알려진 관계), `programs`(이 테이블을 사용하는 애플리케이션 프로그램명).

### 전제 — Oracle 메타데이터 API는 별도 프로젝트가 구축한다

**사용자 확인 완료(2026-08-16)**: Oracle API는 별도 프로젝트에서 구축하며, **본 과제는
그 API가 반환해야 할 데이터 스키마를 정의하는 것까지만 담당**한다. 실제 환경에서도
Oracle에 직접 접속할 수 없다는 것은 확정 사실이다. 즉 아래 "API 계약 명세"는 이 문서의
부차적 절이 아니라 **이 절 자체가 본 과제가 다른 팀에 인도하는 산출물**이다 — 별도
프로젝트는 이 계약대로 응답하는 API를 구현하고, 우리 `OracleConnector`의 실 구현체는
이 계약을 호출하는 얇은 어댑터가 된다.

### API 계약 명세 (다른 프로젝트가 구현할 대상)

계약은 우리 `OracleConnector` 인터페이스(`src/connectors/base.py`)가 요구하는 세 가지
작업에 정확히 대응한다. **행 단위 데이터(실제 데이터 값)는 어떤 엔드포인트도 반환하지
않는다** — 메타데이터(테이블·컬럼 이름과 타입)만 노출한다(보안).

#### ① 컬럼 조회 — `OracleConnector.get_table_columns()`가 소비

```
GET /metadata-api/v1/tables/{table_name}/columns

200 응답:
[
  {"name": "material_id", "type": "VARCHAR2(20)", "nullable": false},
  {"name": "material_name", "type": "VARCHAR2(200)", "nullable": false}
]

404 응답 (테이블 없음):
{"error": "TABLE_NOT_FOUND", "message": "..."}
```

#### ② 컬럼명 패턴 검색 — `OracleConnector.find_related_by_naming()`이 소비 (★핵심)

2만 테이블을 전부 내려받아 클라이언트에서 훑는 것은 비현실적이다. **서버 사이드 검색
엔드포인트가 반드시 필요하다** — 이것이 명명 규칙 신호(`ARCHITECTURE.md` AD-015)의
유일하게 실용적인 구현 방법이다.

```
GET /metadata-api/v1/columns/search?pattern={column_name_pattern}

200 응답:
{
  "pattern": "equipment_id",
  "matches": [
    {"table_name": "EQUIPMENT_MASTER", "column_name": "equipment_id", "type": "VARCHAR2(20)"},
    {"table_name": "EQUIPMENT_STATUS_LOG", "column_name": "equipment_id", "type": "VARCHAR2(20)"}
  ]
}
```

**대체 방식(② 엔드포인트를 못 만드는 경우)**: 전체 테이블·컬럼 메타데이터를 배치로
export하는 엔드포인트(`GET /metadata-api/v1/tables/export?since=<timestamp>`)를 제공하고,
우리 쪽에서 그 스냅샷을 캐싱해 오프라인으로 패턴 매칭한다. 검색 엔드포인트보다 신선도가
떨어지지만(TTL 캐시, PRD `PR-005`) 구현 부담은 API 쪽이 더 작다 — 어느 쪽을 택할지는
별도 프로젝트와 협의한다.

#### ③ 문서화된 관계 조회(있으면) — `OracleConnector.get_dependencies()`가 소비

```
GET /metadata-api/v1/tables/{table_name}/documented-relations

200 응답 (대부분 비어있을 것으로 예상 — 이것이 비정상이 아니라 정상이다):
{"depends_on": [], "referenced_by": []}

200 응답 (드물게 문서화된 경우):
{"depends_on": ["PROCESS_MASTER"], "referenced_by": ["WORK_ORDER"]}
```

이 엔드포인트가 아예 없다면(문서화 자체가 존재하지 않는 시스템이라면) `get_dependencies()`는
목업과 동일하게 정적으로 알려진 소수 관계만 하드코딩된 참고 자료(Confluence 데이터
사전 등)에서 읽어와도 무방하다 — API 계약의 필수 항목은 아니다.

#### `programs` 필드는 API 계약에 없다

어떤 테이블을 어떤 프로그램이 쓰는지는 Oracle이 알 수 있는 정보가 아니다. §2(GitHub)
코드 검색 결과의 부산물로 우리 쪽에서 채운다 — 별도 프로젝트에 요구하지 않는다.

### 목업 ↔ 계약 대응

`data/mock/oracle_schema.json`의 `columns`/`depends_on`/`referenced_by`가 각각 위 계약
①②③의 목업 응답이다. 실 연동 시에는 이 JSON 파일을 위 세 엔드포인트에 대한 HTTP 호출로
교체하기만 하면 된다 — `OracleMockConnector` → `OracleApiConnector`로 구현체만 바뀐다.

### 검증

```bash
python -c "
import json
schema = json.load(open('data/real/oracle_schema.json', encoding='utf-8'))
for name, table in schema['tables'].items():
    assert 'columns' in table and 'depends_on' in table and 'referenced_by' in table
documented_count = sum(1 for t in schema['tables'].values() if t['depends_on'] or t['referenced_by'])
print(f\"{len(schema['tables'])}개 테이블, 그중 문서화된 관계가 있는 테이블 {documented_count}개\")
# 실 환경에서는 documented_count가 전체 대비 매우 낮은 비율일 것으로 예상된다 —
# 그것이 비정상이 아니라 정상이다(검토 5).
"
```

---

## 5. CR ↔ 실제 영향 이력 연계 (Ground Truth) → `cr_resolutions.json`

> `docs/DATA-AI-STRATEGY.md` 검토 1에서 도출된 절이다. 두드림·GitHub·Confluence·Oracle
> 4개 소스만으로는 **"과거 CR이 실제로 무엇에 영향을 미쳤는가"를 알 수 없다.** 이 정보
> 없이는 PRD `QR-001`(영향 범위 분석 누락률)과 `PR-002`(유사 사례 검색 Recall@5)를 측정할
> 기준선(ground truth) 자체가 없다 — 검색이 "잘 됐다"의 판정 기준이 결국 "실제로 비슷한
> 영향을 미쳤는가"이기 때문이다.

### 대상 스키마 (`src/models/resolution.py::CRResolution`)

| 필드 | 타입 | 설명 |
|---|---|---|
| `cr_id` | str | 대상 CR |
| `actual_affected_tables` | list[str] | 실제로 변경된 테이블 |
| `actual_affected_programs` | list[str] | 실제로 변경된 프로그램 |
| `commit_refs` | list[str] | 근거 커밋 해시/PR 번호 |
| `notes` | str | 사전 분석 예상과 실제가 달랐던 경우의 설명 |

### 수집 절차 — 두드림이 아니라 Git 커밋 이력에서 역추적한다

두드림은 이 정보를 관리하지 않는다. 대신 커밋 메시지·PR 제목에 CR ID가 언급되는 관행
(예: `"202609-N00001: 원산지코드 컬럼 추가"`)을 활용해 역으로 구성한다.

1. GitHub Enterprise에서 완료된 CR ID를 커밋 메시지/PR 제목으로 검색한다:
   `GET /search/commits?q=repo:{owner}/{repo}+"202609-N00001"`
2. 매칭된 커밋들의 diff에서 변경된 파일 경로를 추출한다.
3. 파일 경로 → 코드 내 SQL/ORM 참조를 정적 분석해 실제로 접근한 테이블명을 뽑는다
   (완전 자동화가 어려우면 표본 검수로 보완한다 — 상류 저장소가 `programs` 필드를
   자동화 없이 수작업으로 채웠던 것과 같은 수준의 신뢰도로 시작해도 된다).
4. 사전 분석 단계의 예상(`ImpactResult`)과 실제(`CRResolution`)를 비교해 다르면
   `notes`에 그 차이를 기록한다 — 이 기록 자체가 "영향 범위 분석 누락"이 실제로 발생했던
   증거이자, 시스템이 잡아내야 할 목표가 된다.

### 검증

```bash
python -c "
import json
from src.models.resolution import CRResolution
data = json.load(open('data/real/cr_resolutions.json', encoding='utf-8'))
resolutions = [CRResolution(**item) for item in data]
print(f'{len(resolutions)}건 검증 통과')
"
```

---

## 실데이터 적용 체크리스트

- [ ] 4개 소스 모두 `data/real/`에 목업과 동일한 파일명·구조로 저장했다 (GitHub는
      저장소별 하위 폴더 구조, Oracle은 문서화된 관계가 희소할 수 있음을 감안)
- [ ] 저장소는 전체 ~100개가 아니라 언어 스택별 대표 + CR 빈도 상위 표본을 우선 확보했다
- [ ] `cr_resolutions.json`(Ground Truth)을 완료된 CR 표본에 대해 확보했다
- [ ] 각 소스의 "검증" 절차를 통과했다 (Pydantic/AST/JSON 스키마 오류 0건)
- [ ] 민감정보(요청자 개인정보·접속 토큰·API 키)를 마스킹했다
- [ ] `cr_type` 파생 규칙(두드림에 원본 필드가 없는 경우)의 라벨링 결과를 표본 검수했다
- [ ] Oracle 메타데이터 API/MCP가 실제로 존재하고 컬럼 조회에 응답하는지 확인했다
      (본 과제는 이 API를 만들지 않는다는 전제 — 사용자 확인 필요)
- [ ] Mock 커넥터의 데이터 경로를 `data/mock/` → `data/real/`로 전환했다 (커넥터 로직
      자체는 변경하지 않았다 — 변경이 필요했다면 그것은 이 가이드의 스키마 불일치를 의미한다)
- [ ] 전환 후 `pytest`가 여전히 통과한다 (목업 테스트는 `data/mock/`을 계속 참조하므로
      영향받지 않아야 한다)

## 참고 문서

- `docs/PRD.md` — DR-004(목업 데이터셋)·DR-007(Ground Truth 연계)·CO-005(목업 기반 PoC)·CO-009(Git 미사용 제외)·CO-010(Oracle 간접 접근·무FK)·QR-006(커넥터 이식성)
- `docs/ARCHITECTURE.md` — AD-006(벡터 스토어)·AD-012(청킹 전략, Confluence 헤딩 결함)·AD-013(Ground Truth·의도적으로 불완전한 목업)·AD-014(다중 언어 청킹)·AD-015(무FK 증거 기반 영향도 탐지)·AD-016(표본 추출 전략)
- `docs/DATA-AI-STRATEGY.md` — 이 가이드가 다루는 데이터 구조가 왜 그것만으로는 부족한지에 대한 근본 분석 (1차: Ground Truth 부재, 목업 과잉정합성 / 2차: 폴리글랏 규모·무FK 현실 반영)
- `src/connectors/base.py` — 이 문서가 채우는 데이터를 실제로 소비하는 인터페이스
- `CLAUDE.md` — 상류 저장소의 "임의 필드 추정" 실수 사례
