-- Staging model: clean and standardize raw service funnel events
SELECT
    TRIM(event_id) AS event_id,
    TRIM(account_id) AS account_id,
    LOWER(TRIM(channel)) AS channel,
    LOWER(TRIM(stage)) AS stage,
    CAST(response_minutes AS REAL) AS response_minutes,
    CAST(sla_target_minutes AS REAL) AS sla_target_minutes,
    CASE WHEN CAST(response_minutes AS REAL) > CAST(sla_target_minutes AS REAL) THEN 1 ELSE 0 END AS is_sla_breach,
    event_ts
FROM raw_service_events
WHERE event_id IS NOT NULL AND TRIM(event_id) != '';
