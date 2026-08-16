# P2 착수 전 — 두드림 CR 스키마 확정: 20개 필드 전체 반영

- 일자: 2026-08-16
- 브랜치: `P1`
- 트리거: 사용자 지시 — "`data/mock/cr_history.json` CR은 아래 항목을 관리함을
  고려하여 Mockdata를 수정한다. 요청ID는 년월(6자리)-'N'+시리얼(5자리)로 구성된다.
  요청ID, 시스템, 서브시스템, 화면ID, 화면명, 요청제목, 요청내용, 조치계획,
  조치결과, 요청상태, 요청유형, MSP등록일시, 신청자, 신청부서, 요청일시, 접수일시,
  담당자, PI담당자, CI담당자, 조치완료일시"

## 무엇이 바뀌었는가

`CRInfo`는 P1 이후 `cr_id`·`title`·`description`·`cr_type`·`status`·`requester`·
`assignee`·`created_at` 8개 필드짜리 검증되지 않은 최소 스키마였다
(`docs/DATA-GUIDE.md` §1이 "⚠️ 확인 필요"로 표시). 사용자가 두드림의 실제 20개 필드
전체와 요청ID 채번 규칙을 확정해줬다 — Confluence(AD-017)·GitHub(AD-019) MCP 계약
확정과 동일한 성격의 갱신이다.

## 실제 반영

### 모델·코드

- `src/models/cr.py::CRInfo` — 8개 → **20개 필드**로 확장. 두드림 원본 필드 순서를
  그대로 따랐다. `created_at`(임의로 상정했던 필드)을 폐기하고, 실제로는 서로 다른
  4개의 시각(`msp_registered_at`·`requested_at`·`received_at`·`resolved_at`)이
  있었음을 반영했다.
- `src/connectors/mock/doodream_mock.py::get_recent_crs` — 정렬 기준을
  `created_at` → `received_at`(접수일시)로 변경. 메서드명("최근 N일 이내 **접수된**
  CR")과 이제 정확히 일치한다.
- `data/mock/cr_history.json` — 36건 전체 재생성. 각 CR에 시스템/서브시스템/화면ID/
  화면명(도메인별 5개 시스템·10개 화면으로 매핑), 조치계획/조치결과(상태별 조건부
  생성), MSP등록일시/요청일시/접수일시/조치완료일시(ISO 8601), 신청부서, PI/CI담당자
  추가. `202609-N00005`(구 `CR-2609-005`)의 조치결과는 "EQUIPMENT_AUDIT_LOG 뒤늦은
  발견" 서사를 그대로 유지했다.
- `data/mock/cr_resolutions.json` — 10건의 `cr_id`를 신 형식으로 변환.
- `data/mock/commits.json` — 10건의 커밋 메시지에 포함된 CR ID 텍스트를 신 형식으로
  변환.

### 요청ID 형식 변경

`CR-YYMM-NNN`(예: `CR-2607-001`) → `YYYYMM-N00000`(예: `202607-N00001`). 사내
두드림 전체 시스템 기준 월간 일련번호이며, 본 표본(월 12건)은 실제 두드림의 훨씬
큰 월간 발생량(과제계획서 기준 연 약 2,615건)에서 추린 대표 표본이다.

### 부수 발견 — "요청유형"이 실제로 존재하는 필드였다

`docs/DATA-GUIDE.md` 1차 설계는 두드림에 `cr_type`과 동일한 필드가 없을 가능성이
높다고 가정하고 제목·설명 키워드 기반 파생 규칙을 준비해 뒀다. 이번 확정으로
"요청유형"이 원본에 실제로 존재하는 필드임이 드러나 그 파생 규칙은 불필요해졌다 —
Confluence의 "REST일 것"이라는 1차 가정이 틀렸던 것과 같은 종류의, 검증 없이
가정하는 것의 위험을 다시 보여준 사례다.

### 문서

- `docs/ARCHITECTURE.md`: **AD-020** 신규(ADR 19건 → 20건, v0.7). §7 기각 대안 1건,
  §8 추적성 1건 추가.
- `docs/DATA-GUIDE.md` §1: 전면 재작성 — "가정/확인 필요" 표시를 전부 제거하고 확정된
  20개 필드 매핑표·요청ID 채번 규칙으로 교체.
- `docs/ARCHITECTURE.md`·`docs/DATA-AI-STRATEGY.md`·`docs/TO-DO.md`·
  `docs/작업현황.md`·`docs/DATA-GUIDE.md`에서 활성 참조 중인 구 CR ID
  (`CR-2609-005`·`CR-2609-001`)를 신 형식으로 일괄 치환. `docs/work-history/*.md`
  (과거 작업이력 로그)는 당시 표기를 그대로 뒀다 — 그 시점 기록이라는 성격 때문.
- `CLAUDE.md`: 맥락 ⑥ 신규(두드림 CR 스키마 확정), ADR 건수 20건 갱신.

### 테스트

- `tests/test_connectors.py::TestDoodreamMockConnector` — 신 ID 형식 반영, 신규
  3건 추가(`received_at` 내림차순 정렬, 접수 상태의 담당자/조치계획 null 확인,
  완료 상태의 조치결과/조치완료일시 존재 확인).
- `tests/test_models.py` — `CRInfo` 픽스처를 20개 필드 전체로 갱신.

## 검증

```
.venv/Scripts/python.exe -m pytest -q
57 passed in 0.62s
```

## 다음 Phase로 넘기는 것

- P5(영향도 분석)가 CR을 조회할 때 `system_name`/`screen_id`를 AD-018의 저장소
  스코핑 신호로 활용할 수 있다 — CR의 소속 시스템이 곧 관련 저장소를 좁히는 첫 단서.
- P7 골든셋 작성 시 `system_name`/`subsystem_name` 분포를 참고해 시스템별 균형을
  맞출 수 있다.
- **여전히 미결정**: `P1` 브랜치를 계속 쓸지 `main`으로 머지할지 — 이번에도 판단하지
  않았다.
