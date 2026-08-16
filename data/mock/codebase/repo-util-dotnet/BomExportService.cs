// ============================================================
// .NET 유틸리티 서비스 (C#) — BOM 데이터 일괄 추출 배치.
// (CR-2607-006 BOM 트리 조회 관련 야간 배치 연계)
// repo: repo-util-dotnet
// ============================================================
using System.Collections.Generic;
using System.Data.OracleClient;

namespace SamsungHeavy.Util.Bom
{
    public class BomExportService
    {
        private readonly string _connectionString;

        public BomExportService(string connectionString)
        {
            _connectionString = connectionString;
        }

        public List<BomItemRow> GetChildren(string parentItemId)
        {
            var sql = "SELECT item_id, parent_item_id, material_id " +
                      "FROM BOM_ITEM WHERE parent_item_id = :parentItemId";

            using (var conn = new OracleConnection(_connectionString))
            using (var cmd = new OracleCommand(sql, conn))
            {
                cmd.Parameters.Add(":parentItemId", parentItemId);
                conn.Open();
                using (var reader = cmd.ExecuteReader())
                {
                    var results = new List<BomItemRow>();
                    while (reader.Read())
                    {
                        results.Add(new BomItemRow
                        {
                            ItemId = reader.GetString(0),
                            ParentItemId = reader.IsDBNull(1) ? null : reader.GetString(1),
                            MaterialId = reader.GetString(2),
                        });
                    }
                    return results;
                }
            }
        }
    }

    public class BomItemRow
    {
        public string ItemId { get; set; }
        public string ParentItemId { get; set; }
        public string MaterialId { get; set; }
    }
}
