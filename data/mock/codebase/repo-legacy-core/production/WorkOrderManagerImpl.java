package com.samsungheavy.legacycore.production.service;

import org.springframework.jdbc.core.JdbcTemplate;
import java.util.List;

/**
 * WORK_ORDER 조회 및 상태 관리. Spring 1.0 스타일(XML 빈 설정).
 * (CR-2607-004 작업지시서 목록 조회, CR-2609-003 '보류' 상태값 추가로 영향받는 코드)
 * repo: repo-legacy-core.
 */
public class WorkOrderManagerImpl implements WorkOrderManager {

    private final JdbcTemplate jdbcTemplate;

    public WorkOrderManagerImpl(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    public List<WorkOrderVO> listOrdersBySchedule(String scheduleId) {
        String sql = "SELECT order_id, schedule_id, status FROM WORK_ORDER WHERE schedule_id = ?";
        return jdbcTemplate.query(sql, new WorkOrderRowMapper(), scheduleId);
    }

    // CR-2609-003: 상태값이 '진행중'/'완료' 2단계에서 '보류' 포함 3단계로 확장됨에 따라
    // 이 메서드를 호출하는 모든 화면·배치가 신규 상태값을 처리할 수 있어야 한다.
    public void updateStatus(String orderId, String status) {
        String sql = "UPDATE WORK_ORDER SET status = ? WHERE order_id = ?";
        jdbcTemplate.update(sql, status, orderId);
    }
}
