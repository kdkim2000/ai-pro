# P1 보강 — 데이터·AI 활용 전략 재검토 작업이력

- 일자: 2026-08-16
- 브랜치: `P1`
- 트리거: 사용자 지시 — "프로세스를 진행하는 것도 중요하지만 제대로 수행할 수 있는 토대를
  쌓는 것이 더 중요하다. `cr_history.json`과 같은 구조로 데이터를 취득할 수 있으나 원래
  목적을 달성하는 데 얼마나 효과가 있는지 검토하라."

## 무엇을 검토했는가

`docs/DATA-AI-STRATEGY.md`(신규)에 전문을 남겼다. 핵심 결론 세 가지:

1. **두드림 데이터에는 "실제로 무엇이 영향받았는가"가 없다.** `CRInfo`는 요청 시점
   정보뿐이라, PRD의 `QR-001`(누락률)·`PR-002`(Recall@5)를 측정할 기준선이 없었다.
2. **P1에서 만든 목업은 내가 일관되게 지어냈기 때문에 결정론적 조회만으로 완벽히 풀린다.**
   Skill 2(영향도 분석)의 "Oracle 딕셔너리 + 코드베이스 검색" 복합 설계 중 코드베이스
   검색이 실제로 기여하는 부분이 목업에 하나도 없었다.
3. **코퍼스가 너무 작고 균질해 하이브리드 검색의 우위를 증명하지 못할 위험**이 있다
   (기존 TO-DO §10 리스크의 구체화). 이는 지금 고치지 않고 P7 골든셋 설계 원칙으로 명문화.

## 왜 이것이 "토대"인가

이 세 가지를 지금 고치지 않고 P2~P7을 그대로 진행했다면, 결과보고서 시점에 "성능 개선
포인트"·"정량적 성과지표"를 채울 근거 자체가 부실했을 것이다 — 코드는 다 동작하는데
평가기준 §3("적합한 기술을 사용하였는가")에 답할 수 없는 상태였다는 뜻이다. 사용자가
지적한 "프로세스보다 토대"가 정확히 이 문제였다.

## 실제로 반영한 것

1. **`src/models/resolution.py::CRResolution`** + **`data/mock/cr_resolutions.json`**(10건)
   — Ground Truth. PRD에 `DR-007`로 신규 등재(요구사항 53→54건).
2. **`DoodreamConnector.get_resolution()`** 인터페이스 + Mock 구현.
3. **`EQUIPMENT_AUDIT_LOG` 테이블을 FK 없이 추가** (`oracle_ddl.sql`, `oracle_schema.json`) —
   Oracle 딕셔너리 조회로는 안 보이고 코드 검색으로만 발견되는 픽스처.
4. **`EquipmentMonitor.log_status_change_audit()`** 추가 — 실제로 그 테이블에 쓰는 코드.
5. **`CR-2609-005` 상태를 `진행중`→`완료`로 수정** — Ground Truth를 가지려면 완료 상태여야
   논리적으로 맞다. 이 CR의 `CRResolution`이 "사전 분석 예상과 실제가 달랐던 근접 실패
   사례"로, 검토 1·2를 하나의 서사로 묶는다.
6. **테스트 4건 추가** — Ground Truth 조회 2건 + "딕셔너리로는 안 보이고 코드 검색으로는
   보인다"는 성질을 고정하는 대조 테스트 2건(`test_hidden_dependency_not_visible_via_
   oracle_dictionary_alone` / `test_hidden_dependency_is_discoverable_via_code_search`).

## 문서 갱신

- `docs/ARCHITECTURE.md`: `AD-013`(골든셋 Ground Truth 소스와 의도적으로 불완전한 목업
  설계) 신규 ADR. ADR 12건 → 13건.
- `docs/PRD.md`: `DR-007` 신규. 데이터 요구사항 6→7건, 총 53→54건.
- `docs/DATA-GUIDE.md`: "5. CR↔실제 영향 이력 연계(Ground Truth)" 절 추가 — 두드림이 아닌
  Git 커밋 역추적 절차.
- `docs/TO-DO.md`: P1에 보강 내역 기록, P7에 골든셋 태깅 원칙(`bm25-favorable`/
  `dense-favorable`/`rerank-critical`) 및 `CR-2609-005`를 필수 골든 케이스로 명시, C9 DoD
  갱신, Ablation 리스크 항목에 교차 참조 추가.
- `CLAUDE.md`: "반드시 알아야 할 맥락"에 4번째 항목 추가, P1 절에 보강 내역 반영.
- `README.md`: 문서 지도에 `DATA-AI-STRATEGY.md` 추가.

## 검증

```
pytest -v
37 passed in 0.76s
```

## 다음 Phase로 넘기는 것

- **검토 3(코퍼스 다양성)은 지금 실행하지 않았다.** 골든셋 질의문을 작성하는 P7 시점에
  `bm25-favorable`/`dense-favorable`/`rerank-critical` 세 유형을 의도적으로 섞어야 한다.
  지금 CR 본문을 억지로 바꿔쓰면 검토 2를 해결하려고 만든 "같은 도메인 용어 공유"라는
  장점을 해친다.
- P5(영향도 분석 Skill)는 `EQUIPMENT_AUDIT_LOG` 사례를 반드시 통과해야 하는 최소 기준으로
  삼는다 — Oracle 딕셔너리 조회만 구현하고 코드 검색을 생략하면 이 테스트가 실패로 드러나야
  한다(현재는 커넥터 수준 테스트만 있고, Skill 자체는 P5에서 구현).
- P7 골든셋 규모(3유형×3건 이상)를 채울 때 `cr_resolutions.json`의 10건을 우선 활용하고,
  부족하면 같은 원칙으로 추가한다.
