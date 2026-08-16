package com.samsungheavy.apigateway.bom.controller;

import com.samsungheavy.apigateway.bom.service.BomTreeService;
import com.samsungheavy.apigateway.bom.dto.BomItemDto;
import org.springframework.web.bind.annotation.*;

/**
 * BOM(자재명세서) 트리 조회 REST API. BOM_ITEM(parent_item_id 자기참조)을 재귀 조회한다.
 * (CR-2607-006 BOM 트리 조회, CR-2608-006 다단계 펼치기, CR-2609-004 재귀 조회 성능 개선)
 * repo: repo-api-gateway.
 */
@RestController
@RequestMapping("/api/v1/bom")
public class BomTreeController {

    private final BomTreeService bomTreeService;

    public BomTreeController(BomTreeService bomTreeService) {
        this.bomTreeService = bomTreeService;
    }

    @GetMapping("/{rootItemId}/tree")
    public BomItemDto getTree(@PathVariable String rootItemId, @RequestParam(defaultValue = "-1") int maxDepth) {
        // CR-2608-006: maxDepth=-1이면 전체 펼치기 (기존에는 3단계 고정)
        return bomTreeService.buildTree(rootItemId, maxDepth);
    }

    @GetMapping("/by-drawing/{drawingNo}")
    public BomItemDto getByDrawing(@PathVariable String drawingNo) {
        // CR-2607-012: DRAWING_MASTER.material_id를 매개로 BOM_ITEM과 연계 조회
        return bomTreeService.findByDrawingNo(drawingNo);
    }
}
