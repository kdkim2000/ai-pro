package com.samsungheavy.legacycore.material.service;

import com.samsungheavy.legacycore.material.dao.MaterialDao;
import com.samsungheavy.legacycore.material.vo.MaterialStockVO;

import java.util.List;

/**
 * 자재 입출고/재고 조회 서비스. MATERIAL_MASTER, MATERIAL_STOCK 테이블에 대응.
 * (CR-2607-001 입출고 현황 조회, CR-2607-008 부족 알림 근거 코드)
 *
 * Spring 1.0 스타일 — 어노테이션 없이 XML(applicationContext-material.xml)에서
 * 생성자 주입으로 구성된다. repo: repo-legacy-core (운영 핵심 레거시 저장소).
 */
public class MaterialServiceImpl implements MaterialService {

    private final MaterialDao materialDao;

    // XML 빈 설정으로 주입됨 — applicationContext-material.xml 참조
    public MaterialServiceImpl(MaterialDao materialDao) {
        this.materialDao = materialDao;
    }

    public List<MaterialStockVO> getStockByWarehouse(String warehouseCode) {
        return materialDao.selectStockByWarehouse(warehouseCode);
    }

    public List<MaterialStockVO> findShortageMaterials() {
        return materialDao.selectShortageMaterials();
    }
}
