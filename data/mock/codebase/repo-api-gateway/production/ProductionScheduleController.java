package com.samsungheavy.apigateway.production.controller;

import com.samsungheavy.apigateway.production.service.ProductionScheduleService;
import com.samsungheavy.apigateway.production.dto.ProductionScheduleDto;
import org.springframework.web.bind.annotation.*;

import java.util.List;

/**
 * 생산계획 REST API. 레거시 코어(repo-legacy-core, PRODUCTION_SCHEDULE/WORK_ORDER)를
 * 감싸는 신규 SpringBoot 계층. repo: repo-api-gateway.
 * (CR-2608-001 공정코드 검색조건 추가, CR-2609-006 공정마스터 FK 추가 관련 API)
 */
@RestController
@RequestMapping("/api/v1/production-schedules")
public class ProductionScheduleController {

    private final ProductionScheduleService scheduleService;

    public ProductionScheduleController(ProductionScheduleService scheduleService) {
        this.scheduleService = scheduleService;
    }

    @GetMapping
    public List<ProductionScheduleDto> getByProcessCode(@RequestParam String processCode) {
        // CR-2608-001: process_code 검색조건 — PRODUCTION_SCHEDULE.process_code, PROCESS_MASTER 참조
        return scheduleService.getSchedulesByProcess(processCode);
    }

    @GetMapping("/{scheduleId}/achievement-rate")
    public double getAchievementRate(@PathVariable String scheduleId) {
        // CR-2608-008: 소수점 첫째 자리까지 표시 (계산 자체는 서비스 계층 책임)
        return scheduleService.calculateAchievementRate(scheduleId);
    }
}
