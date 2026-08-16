package com.samsungheavy.legacycore.material.dao;

import org.springframework.jdbc.core.JdbcTemplate;
import java.util.List;

/**
 * MATERIAL_MASTER, MATERIAL_STOCK 조회 DAO. JdbcTemplate 기반 순수 SQL(JPA 미사용).
 * repo: repo-legacy-core.
 */
public class MaterialDaoImpl implements MaterialDao {

    private final JdbcTemplate jdbcTemplate;

    public MaterialDaoImpl(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    public List<MaterialStockVO> selectStockByWarehouse(String warehouseCode) {
        String sql = "SELECT material_id, warehouse_code, quantity, safety_stock_qty "
                   + "FROM MATERIAL_STOCK WHERE warehouse_code = ?";
        return jdbcTemplate.query(sql, new MaterialStockRowMapper(), warehouseCode);
    }

    public List<MaterialStockVO> selectShortageMaterials() {
        String sql = "SELECT material_id, warehouse_code, quantity, safety_stock_qty "
                   + "FROM MATERIAL_STOCK WHERE quantity < safety_stock_qty";
        return jdbcTemplate.query(sql, new MaterialStockRowMapper());
    }

    public MaterialVO selectMaterial(String materialId) {
        String sql = "SELECT material_id, material_name, origin_code FROM MATERIAL_MASTER WHERE material_id = ?";
        return jdbcTemplate.queryForObject(sql, new MaterialRowMapper(), materialId);
    }

    // ⚠️ WAREHOUSE_MASTER는 Oracle 딕셔너리에 FK로 문서화되어 있지 않다(oracle_schema.json
    // 참조) — warehouse_code를 매개로 MATERIAL_STOCK과 실제로 조인되는 관계는 이 코드처럼
    // 실제 사용 증거로만 확인된다 (docs/DATA-AI-STRATEGY.md 검토 5).
    public List<WarehouseSummaryVO> selectStockWithWarehouseInfo(String warehouseCode) {
        String sql = "SELECT s.material_id, s.quantity, w.warehouse_name, w.region "
                   + "FROM MATERIAL_STOCK s JOIN WAREHOUSE_MASTER w ON s.warehouse_code = w.warehouse_code "
                   + "WHERE s.warehouse_code = ?";
        return jdbcTemplate.query(sql, new WarehouseSummaryRowMapper(), warehouseCode);
    }
}
