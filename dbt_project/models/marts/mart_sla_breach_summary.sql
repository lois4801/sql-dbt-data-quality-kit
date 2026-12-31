-- Analytical mart: SLA breach summary by account tier
SELECT
    a.tier,
    COUNT(*) AS ticket_count,
    SUM(e.is_sla_breach) AS breach_count,
    ROUND(100.0 * SUM(e.is_sla_breach) / COUNT(*), 2) AS breach_rate_pct
FROM stg_service_events e
INNER JOIN stg_customer_accounts a ON e.account_id = a.account_id
GROUP BY a.tier;
