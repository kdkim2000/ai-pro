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

### 대상 스키마 (`src/models/cr.py::CRInfo`)

| 필드 | 타입 | 설명 |
|---|---|---|
| `cr_id` | str | CR 고유 식별자 |
| `title` | str | 제목 |
| `description` | str | 설명 |
| `cr_type` | `new_dev`\|`feature_change`\|`db_change` | 3분류 — **두드림 원본에 동일 필드가 없을 가능성이 높다** |
| `status` | str | 처리 상태 |
| `requester` | str | 요청자 |
| `assignee` | str \| null | 담당자 |
| `created_at` | str (`YYYY-MM-DD`) | 접수일 |

### 수집 절차 (템플릿 — 실제 API 경로는 확인 필요)

1. 두드림 API 또는 읽기 전용 DB 뷰에서 최근 N개월 CR 목록을 조회한다. 예시:
   `GET /api/v1/change-requests?since=2026-01-01&status=all`
2. 아래 매핑표로 필드를 변환한다.
3. `cr_type`이 원본에 없으면 **제목·설명 키워드 규칙 또는 담당자 확인**으로 라벨링한다
   (예: "신규 개발"·"화면 개발" 포함 → `new_dev`, "변경"·"수정" → `feature_change`,
   "컬럼"·"테이블"·"스키마" 포함 → `db_change`). 이 규칙 자체가 완벽하지 않으므로,
   라벨링 결과를 표본 검수한다.
4. `data/real/cr_history.json`으로 저장한다.

### 필드 매핑표 (예시 — ⚠️ 두드림 실제 필드명으로 교체 필요)

| 두드림 원본 필드(가정) | → | 우리 스키마 필드 | 확인 필요 여부 |
|---|---|---|---|
| `reqId` | → | `cr_id` | ⚠️ 확인 필요 |
| `reqTitle` | → | `title` | ⚠️ 확인 필요 |
| `reqDesc` | → | `description` | ⚠️ 확인 필요 |
| (원본에 없음) | → | `cr_type` | ⚠️ 파생 규칙 필요 (위 3번 참조) |
| `reqStatus` | → | `status` | ⚠️ 확인 필요 |
| `reqUserName` | → | `requester` | ⚠️ 확인 필요, 개인정보 마스킹 대상 |
| `assigneeName` | → | `assignee` | ⚠️ 확인 필요 |
| `reqDate` | → | `created_at` | ISO 날짜로 변환 |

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

## 2. GitHub Enterprise → `codebase/`

### 대상 구조

`data/mock/codebase/` 아래 디렉터리 구조 그대로인 `.py` 파일 트리. 별도 메타데이터 파일은
없다 — 파일 경로 자체가 `doc_id`(P2 청킹의 출처 정보)로 쓰인다.

### 수집 절차

1. 대상 저장소를 선정한다. 전체 저장소를 내려받지 않고 **분석 대상 경로만 선별**한다
   (사내 정책상 전체 클론이 제한될 수 있고, T2-1 가이드가 지적한 "120개 저장소 전체
   선인덱싱은 비현실적" 문제와 동일한 이유).
2. `git archive --format=tar HEAD -- <대상 경로>` 또는 GitHub API
   `GET /repos/{owner}/{repo}/contents/{path}` 재귀 호출로 파일을 export한다.
3. 원본 디렉터리 구조를 유지한 채 `data/real/codebase/`에 복사한다.
4. 파일 내 주석에 포함된 접속 정보·API 키 등 민감정보를 마스킹한다(SR-001).
5. 인코딩은 UTF-8로 통일한다.

### 검증

```bash
python -c "
import ast, pathlib
for p in pathlib.Path('data/real/codebase').rglob('*.py'):
    ast.parse(p.read_text(encoding='utf-8'))
print('전체 파일 파싱 성공')
"
```

---

## 3. Confluence → `confluence/*.md`

### 대상 구조

`data/mock/confluence/` 아래, 파일명이 문서 제목이고 본문이 `#`/`##`/`###` 헤딩 구조를
가진 Markdown 파일들.

### 수집 절차 (템플릿 — 실제 API 인증 방식은 확인 필요)

1. 대상 Space를 선정한다. 문서량이 많으면(T2-1 가이드의 "전체 사전 색인 비현실적" 판단과
   동일) 우선순위 Space 목록을 먼저 문서화한다.
2. Confluence REST API로 페이지 목록과 본문을 조회한다:
   `GET /rest/api/content?spaceKey=<SPACE>&expand=body.storage`
3. 응답의 `body.storage.value`(HTML)를 Markdown으로 변환한다. **이때 순서가 중요하다** —
   `<h1>`~`<h3>` 태그를 먼저 `#`/`##`/`###` 마커로 바꾼 뒤 나머지 HTML 태그를 제거한다.
   순서를 반대로 하면(태그를 먼저 지우면) 헤딩 마커가 사라져 P2의 헤딩 기반 청킹이
   영영 발동하지 않는다 — `docs/ARCHITECTURE.md` AD-012에서 지적한 상류 저장소의
   실제 결함이 바로 이 순서 실수였다.
4. `제목.md` 파일명으로 `data/real/confluence/`에 저장한다.

### 필드 매핑표

| Confluence 원본 필드 | → | 목업 구조 |
|---|---|---|
| `title` | → | 파일명(`<title>.md`) |
| `body.storage.value` (HTML → 변환) | → | 파일 본문 (Markdown, 헤딩 보존) |
| `space.key` | → | (파일에는 없음 — 커넥터가 조회 시 별도 인자로 전달) |

### 검증

각 파일의 첫 줄이 `# `로 시작하는지, 즉 최소 1개 이상의 H1 헤딩이 있는지 확인한다.

---

## 4. Oracle 19c 딕셔너리 → `oracle_schema.json`

### 대상 스키마

`data/mock/oracle_schema.json`의 `tables.<TABLE_NAME>` 구조: `columns`(컬럼 목록),
`depends_on`(이 테이블이 참조하는 테이블), `referenced_by`(이 테이블을 참조하는 테이블),
`programs`(이 테이블을 사용하는 애플리케이션 프로그램명).

### 수집 절차 (SQL은 Oracle 표준 딕셔너리 뷰이므로 신뢰 가능 — `owner`만 실제 값으로 교체)

**컬럼 정보** (`columns`):

```sql
SELECT table_name, column_name, data_type, nullable
FROM ALL_TAB_COLUMNS
WHERE owner = :schema_owner
ORDER BY table_name, column_id;
```

**FK 의존 관계** (`depends_on` / `referenced_by`) — FK는 `ALL_DEPENDENCIES`가 아니라
`ALL_CONSTRAINTS` + `ALL_CONS_COLUMNS` 조합으로 조회한다:

```sql
SELECT a.table_name AS child_table, c_pk.table_name AS parent_table
FROM all_constraints a
JOIN all_constraints c_pk
  ON a.r_constraint_name = c_pk.constraint_name
 AND a.r_owner = c_pk.owner
WHERE a.constraint_type = 'R'
  AND a.owner = :schema_owner;
```

이 쿼리 결과에서 `child_table`의 `depends_on`에 `parent_table`을 추가하고, `parent_table`의
`referenced_by`에 `child_table`을 추가한다(양방향을 함께 채운다 — 목업 JSON도 이 규칙을
따른다).

**프로시저·뷰 의존성**(참고, 본 과제 범위에서는 테이블 간 FK만 사용):

```sql
SELECT referenced_name, name, type
FROM ALL_DEPENDENCIES
WHERE owner = :schema_owner AND referenced_type = 'TABLE';
```

**`programs` 필드**: Oracle 딕셔너리에는 없는 애플리케이션 계층 지식이다. GitHub 커넥터로
테이블명을 코드베이스에서 검색해 어떤 프로그램이 사용하는지 수작업 또는 휴리스틱으로
채운다(목업에서 `MaterialService` 등을 채운 방식과 동일). 완전 자동화가 어려우므로
표본 검수를 거친다.

### 검증

```bash
python -c "
import json
schema = json.load(open('data/real/oracle_schema.json', encoding='utf-8'))
for name, table in schema['tables'].items():
    assert 'columns' in table and 'depends_on' in table and 'referenced_by' in table
print(f\"{len(schema['tables'])}개 테이블 검증 통과\")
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
(예: `"CR-2609-001: 원산지코드 컬럼 추가"`)을 활용해 역으로 구성한다.

1. GitHub Enterprise에서 완료된 CR ID를 커밋 메시지/PR 제목으로 검색한다:
   `GET /search/commits?q=repo:{owner}/{repo}+"CR-2609-001"`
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

- [ ] 4개 소스 모두 `data/real/`에 목업과 동일한 파일명·구조로 저장했다
- [ ] `cr_resolutions.json`(Ground Truth)을 완료된 CR 표본에 대해 확보했다
- [ ] 각 소스의 "검증" 절차를 통과했다 (Pydantic/AST/JSON 스키마 오류 0건)
- [ ] 민감정보(요청자 개인정보·접속 토큰·API 키)를 마스킹했다
- [ ] `cr_type` 파생 규칙(두드림에 원본 필드가 없는 경우)의 라벨링 결과를 표본 검수했다
- [ ] Mock 커넥터의 데이터 경로를 `data/mock/` → `data/real/`로 전환했다 (커넥터 로직
      자체는 변경하지 않았다 — 변경이 필요했다면 그것은 이 가이드의 스키마 불일치를 의미한다)
- [ ] 전환 후 `pytest`가 여전히 통과한다 (목업 테스트는 `data/mock/`을 계속 참조하므로
      영향받지 않아야 한다)

## 참고 문서

- `docs/PRD.md` — DR-004(목업 데이터셋)·DR-007(Ground Truth 연계)·CO-005(목업 기반 PoC)·QR-006(커넥터 이식성)
- `docs/ARCHITECTURE.md` — AD-006(벡터 스토어)·AD-012(청킹 전략, Confluence 헤딩 결함)·AD-013(Ground Truth·의도적으로 불완전한 목업)
- `docs/DATA-AI-STRATEGY.md` — 이 가이드가 다루는 데이터 구조가 왜 그것만으로는 부족한지에 대한 근본 분석
- `src/connectors/base.py` — 이 문서가 채우는 데이터를 실제로 소비하는 인터페이스
- `CLAUDE.md` — 상류 저장소의 "임의 필드 추정" 실수 사례
