-- Staging model: normalize raw customer accounts
SELECT
    TRIM(account_id) AS account_id,
    TRIM(UPPER(region_code)) AS region_code,
    LOWER(TRIM(tier)) AS tier,
    created_at
FROM raw_customer_accounts
WHERE account_id IS NOT NULL AND TRIM(account_id) != '';
