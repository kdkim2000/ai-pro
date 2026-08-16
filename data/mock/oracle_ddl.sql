-- ============================================================
-- 목업 Oracle 19c 스키마 (중공업IT파트 생산관리 도메인 축약판)
-- 이 DDL은 사람이 읽는 참고용 원본이다. Mock Oracle Connector가 실제로 서빙하는
-- 구조화 데이터는 data/mock/oracle_schema.json이며, 두 파일은 항상 일치해야 한다.
--
-- 컬럼 옆 주석의 CR-XXXX 표기는 해당 컬럼/제약을 추가한 CR을 가리킨다
-- (data/mock/cr_history.json의 db_change 유형과 대응).
-- ============================================================

CREATE TABLE PROCESS_MASTER (
    process_code   VARCHAR2(10) PRIMARY KEY,
    process_name   VARCHAR2(100) NOT NULL
);

CREATE TABLE MATERIAL_MASTER (
    material_id    VARCHAR2(20) PRIMARY KEY,
    material_name  VARCHAR2(200) NOT NULL,
    origin_code    VARCHAR2(10)               -- CR-2609-001: 원산지코드 컬럼 추가
);

CREATE TABLE MATERIAL_STOCK (
    material_id      VARCHAR2(20) NOT NULL REFERENCES MATERIAL_MASTER(material_id),
    warehouse_code   VARCHAR2(10) NOT NULL,
    quantity         NUMBER NOT NULL,
    safety_stock_qty NUMBER DEFAULT 0,        -- CR-2609-008: 안전재고 기준값 컬럼 추가
    PRIMARY KEY (material_id, warehouse_code)
);

CREATE TABLE PRODUCTION_SCHEDULE (
    schedule_id    VARCHAR2(20) PRIMARY KEY,
    process_code   VARCHAR2(10) NOT NULL REFERENCES PROCESS_MASTER(process_code), -- CR-2609-006: FK 추가
    planned_qty    NUMBER NOT NULL,
    actual_qty     NUMBER DEFAULT 0
);

CREATE TABLE WORK_ORDER (
    order_id     VARCHAR2(20) PRIMARY KEY,
    schedule_id  VARCHAR2(20) NOT NULL REFERENCES PRODUCTION_SCHEDULE(schedule_id),
    status       VARCHAR2(10) DEFAULT '진행중'
                 CHECK (status IN ('진행중', '완료', '보류'))  -- CR-2609-003: '보류' 상태값 추가
);

CREATE TABLE WORK_ORDER_HISTORY (                              -- CR-2609-011: 이력 테이블 신규 생성
    history_id   VARCHAR2(20) PRIMARY KEY,
    order_id     VARCHAR2(20) NOT NULL REFERENCES WORK_ORDER(order_id),
    old_status   VARCHAR2(10),
    new_status   VARCHAR2(10),
    changed_at   DATE DEFAULT SYSDATE
);

CREATE TABLE BOM_ITEM (
    item_id          VARCHAR2(20) PRIMARY KEY,
    parent_item_id   VARCHAR2(20) REFERENCES BOM_ITEM(item_id),  -- 자기참조
    material_id      VARCHAR2(20) NOT NULL REFERENCES MATERIAL_MASTER(material_id),
    valid_from       DATE,                                        -- CR-2609-012
    valid_to         DATE                                         -- CR-2609-012
);

CREATE INDEX IX_BOM_ITEM_PARENT ON BOM_ITEM(parent_item_id);      -- CR-2609-004: 재귀 조회 성능 개선

CREATE TABLE DEFECT_TYPE_CODE (                                    -- CR-2609-009: 표준 코드값 테이블
    defect_type_code   VARCHAR2(10) PRIMARY KEY,
    defect_type_name   VARCHAR2(100) NOT NULL
);

CREATE TABLE QUALITY_INSPECTION (
    inspection_id      VARCHAR2(20) PRIMARY KEY,
    material_id        VARCHAR2(20) NOT NULL REFERENCES MATERIAL_MASTER(material_id),
    inspection_date     DATE NOT NULL,
    defect_type         VARCHAR2(50),  -- CR-2609-009 전환 전까지는 자유 텍스트 (표준화 예정)
    defect_type_code    VARCHAR2(10) REFERENCES DEFECT_TYPE_CODE(defect_type_code)  -- CR-2609-009
)
PARTITION BY RANGE (inspection_date)   -- CR-2609-002: 월 단위 파티셔닝 적용
INTERVAL (NUMTOYMINTERVAL(1, 'MONTH'))
(PARTITION p_initial VALUES LESS THAN (DATE '2026-01-01'));

CREATE TABLE EQUIPMENT_MASTER (
    equipment_id     VARCHAR2(20) PRIMARY KEY,
    equipment_name   VARCHAR2(100) NOT NULL,
    owner_dept_code  VARCHAR2(10)               -- CR-2609-010: 담당 부서 컬럼 추가
);

CREATE TABLE EQUIPMENT_STATUS_LOG (
    log_id         VARCHAR2(20) PRIMARY KEY,
    equipment_id   VARCHAR2(20) NOT NULL REFERENCES EQUIPMENT_MASTER(equipment_id),
    status         VARCHAR2(10) NOT NULL,        -- '가동' / '정지' / '점검중'
    duration_min   NUMBER NOT NULL,
    logged_at      DATE DEFAULT SYSDATE
);

CREATE TABLE EQUIPMENT_MAINTENANCE (
    maintenance_id   VARCHAR2(20) PRIMARY KEY,
    equipment_id     VARCHAR2(20) NOT NULL REFERENCES EQUIPMENT_MASTER(equipment_id),
    cycle_unit       VARCHAR2(10) DEFAULT '월',  -- CR-2608-011: 주/월/분기 반복 주기 설정
    next_due_date    DATE
);

-- ⚠️ 의도적 설계: FK 미선언 테이블 (docs/DATA-AI-STRATEGY.md 검토 2 참조)
-- EquipmentMonitor가 equipment_id 기준으로 이 테이블에 기록하지만, FK 제약이 없어
-- ALL_CONSTRAINTS 기반 의존성 조회(get_dependencies)로는 EQUIPMENT_MASTER와의 관계가
-- 드러나지 않는다. 코드베이스 검색(GitHub Connector)으로만 발견 가능한 "숨은 의존성" 픽스처.
CREATE TABLE EQUIPMENT_AUDIT_LOG (
    audit_id       VARCHAR2(20) PRIMARY KEY,
    equipment_id   VARCHAR2(20) NOT NULL,  -- FK 없음: 감사 로그 테이블이 성능상 FK를 생략한 실무 안티패턴을 재현
    old_status     VARCHAR2(10),
    new_status     VARCHAR2(10),
    logged_at      DATE DEFAULT SYSDATE
);

CREATE TABLE DRAWING_MASTER (
    drawing_no     VARCHAR2(20) PRIMARY KEY,
    material_id    VARCHAR2(20) REFERENCES MATERIAL_MASTER(material_id),
    revision_no    NUMBER DEFAULT 1,             -- CR-2609-007
    revision_date  DATE                          -- CR-2609-007
);

-- ============================================================
-- 2차 검토(docs/DATA-AI-STRATEGY.md 검토 5·6) 반영: 무관 도메인 노이즈 테이블 +
-- "문서화되지 않았지만 실제로는 관계있는" 테이블. 실 운영 Oracle은 이런 테이블이
-- 물리적 FK 없이 약 2만 개 섞여 있다 — 아래는 그 성질을 24개 규모로 축소 재현한 것.
-- 이 구간의 테이블은 전부 FK를 선언하지 않는다(실제 관행과 동일하게, 위 도메인
-- 테이블들만 예외적으로 FK를 넣어둔 것이며 실 운영에는 위 도메인 테이블들도 FK가 없다).
-- ============================================================

CREATE TABLE HR_EMPLOYEE (
    employee_id  VARCHAR2(20) PRIMARY KEY,
    name         VARCHAR2(50) NOT NULL,
    dept_code    VARCHAR2(10)
);

CREATE TABLE HR_ATTENDANCE_LOG (
    -- ⚠️ status·logged_at 컬럼명이 EQUIPMENT_STATUS_LOG와 우연히 같다 (거짓양성 유발용)
    employee_id  VARCHAR2(20) NOT NULL,
    status       VARCHAR2(10),
    logged_at    DATE DEFAULT SYSDATE
);

CREATE TABLE FINANCE_INVOICE (
    invoice_id   VARCHAR2(20) PRIMARY KEY,
    customer_id  VARCHAR2(20) NOT NULL,
    amount       NUMBER NOT NULL,
    status       VARCHAR2(10)
);

CREATE TABLE VENDOR_MASTER (
    vendor_id    VARCHAR2(20) PRIMARY KEY,
    vendor_name  VARCHAR2(100) NOT NULL
);

CREATE TABLE CONTRACT_MASTER (
    contract_id  VARCHAR2(20) PRIMARY KEY,
    vendor_id    VARCHAR2(20) NOT NULL
);

CREATE TABLE PURCHASE_ORDER (
    -- ⚠️ material_id로 MATERIAL_MASTER와 실제 연관되지만 FK 미선언 (진짜 관계, 미문서화)
    po_id        VARCHAR2(20) PRIMARY KEY,
    vendor_id    VARCHAR2(20) NOT NULL,
    material_id  VARCHAR2(20) NOT NULL,
    quantity     NUMBER NOT NULL
);

CREATE TABLE WAREHOUSE_MASTER (
    -- ⚠️ warehouse_code로 MATERIAL_STOCK과 실제 연관되지만 FK 미선언 (진짜 관계, 미문서화)
    warehouse_code  VARCHAR2(10) PRIMARY KEY,
    warehouse_name  VARCHAR2(100) NOT NULL,
    region          VARCHAR2(50)
);

CREATE TABLE SYSTEM_AUDIT_LOG (
    -- ⚠️ '_AUDIT_LOG' 접미사가 EQUIPMENT_AUDIT_LOG와 같다 (거짓양성 유발용)
    log_id     VARCHAR2(20) PRIMARY KEY,
    actor_id   VARCHAR2(20) NOT NULL,
    action     VARCHAR2(50) NOT NULL,
    logged_at  DATE DEFAULT SYSDATE
);
