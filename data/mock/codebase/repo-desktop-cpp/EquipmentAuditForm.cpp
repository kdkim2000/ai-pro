//---------------------------------------------------------------------------
// C++ Builder VCL 폼 유닛 (실제로는 .cpp/.h/.dfm 세 파일 세트, 여기서는 로직만 발췌).
// 설비 데스크톱 관리 도구 — 설비 상태 변경 시 감사 로그를 기록한다.
// (CR-2609-005 근거 코드)
//
// ⚠️ 의도적 픽스처(docs/DATA-AI-STRATEGY.md 검토 2·5): EQUIPMENT_AUDIT_LOG는 Oracle
// 딕셔너리에 FK로 선언되어 있지 않다(data/mock/oracle_ddl.sql 참조). 즉
// OracleConnector.get_dependencies("EQUIPMENT_MASTER")만으로는 이 테이블이
// 영향받는다는 사실을 알 수 없고, 이 파일처럼 코드를 직접 검색해야만 발견된다 —
// 이 사실이 Python이 아니라 C++인 것 자체가 "언어와 무관하게 재현되는 성질"임을
// 보여준다(검토 4).
// repo: repo-desktop-cpp
//---------------------------------------------------------------------------
#include "EquipmentAuditForm.h"
#include "OracleQuery.h"

void __fastcall TEquipmentAuditForm::LogStatusChangeAudit(
    AnsiString EquipmentId, AnsiString OldStatus, AnsiString NewStatus)
{
    TOracleQuery *qry = new TOracleQuery(this);
    qry->SQL->Add("INSERT INTO EQUIPMENT_AUDIT_LOG (equipment_id, old_status, new_status) ");
    qry->SQL->Add("VALUES (:equipment_id, :old_status, :new_status)");
    qry->ParamByName("equipment_id")->AsString = EquipmentId;
    qry->ParamByName("old_status")->AsString = OldStatus;
    qry->ParamByName("new_status")->AsString = NewStatus;
    qry->ExecSQL();
    delete qry;
}

double __fastcall TEquipmentAuditForm::GetMaintenanceDueCount(AnsiString EquipmentId)
{
    // CR-2607-010 근거 코드 — EQUIPMENT_MAINTENANCE 조회
    TOracleQuery *qry = new TOracleQuery(this);
    qry->SQL->Add("SELECT COUNT(*) AS cnt FROM EQUIPMENT_MAINTENANCE WHERE equipment_id = :equipment_id");
    qry->ParamByName("equipment_id")->AsString = EquipmentId;
    qry->Open();
    double result = qry->FieldByName("cnt")->AsFloat;
    qry->Close();
    delete qry;
    return result;
}
