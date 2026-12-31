-- Analytical mart: daily conversion funnel and response KPIs by region and channel
SELECT
    SUBSTR(e.event_ts, 1, 10) AS event_date,
    a.region_code,
    e.channel,
    COUNT(*) AS total_events,
    SUM(CASE WHEN e.stage = 'converted' THEN 1 ELSE 0 END) AS converted_events,
    ROUND(100.0 * SUM(CASE WHEN e.stage = 'converted' THEN 1 ELSE 0 END) / COUNT(*), 2) AS conversion_rate_pct,
    ROUND(AVG(e.response_minutes), 2) AS avg_response_minutes
FROM stg_service_events e
INNER JOIN stg_customer_accounts a ON e.account_id = a.account_id
GROUP BY SUBSTR(e.event_ts, 1, 10), a.region_code, e.channel;
