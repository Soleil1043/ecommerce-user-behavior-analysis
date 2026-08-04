-- 04. 用户同期群留存分析(Cohort Retention)
-- 说明：按首次购买月份分组，追踪后续每月的留存用户数
WITH first_purchase AS (
    SELECT
        user_id,
        DATE_FORMAT(MIN(order_date), '%Y-%m') AS cohort_month,
        DATE_FORMAT(MIN(order_date), '%Y%m') AS cohort_yyyymm
    FROM orders
    WHERE status = 'paid'
    GROUP BY user_id
),
user_month_activity AS (
    SELECT
        o.user_id,
        DATE_FORMAT(o.order_date, '%Y%m') AS activity_yyyymm
    FROM orders o
    WHERE o.status = 'paid'
    GROUP BY o.user_id, DATE_FORMAT(o.order_date, '%Y%m')
),
cohort_data AS (
    SELECT
        fp.cohort_month,
        PERIOD_DIFF(uma.activity_yyyymm, fp.cohort_yyyymm) AS month_offset,
        fp.user_id
    FROM first_purchase fp
    JOIN user_month_activity uma ON fp.user_id = uma.user_id
)
SELECT
    cohort_month,
    COUNT(DISTINCT CASE WHEN month_offset = 0 THEN user_id END) AS month_0,
    COUNT(DISTINCT CASE WHEN month_offset = 1 THEN user_id END) AS month_1,
    COUNT(DISTINCT CASE WHEN month_offset = 2 THEN user_id END) AS month_2,
    COUNT(DISTINCT CASE WHEN month_offset = 3 THEN user_id END) AS month_3,
    COUNT(DISTINCT CASE WHEN month_offset = 4 THEN user_id END) AS month_4,
    COUNT(DISTINCT CASE WHEN month_offset = 5 THEN user_id END) AS month_5,
    ROUND(COUNT(DISTINCT CASE WHEN month_offset = 1 THEN user_id END) * 100.0 /
        NULLIF(COUNT(DISTINCT CASE WHEN month_offset = 0 THEN user_id END), 0), 1) AS m1_retention_pct,
    ROUND(COUNT(DISTINCT CASE WHEN month_offset = 3 THEN user_id END) * 100.0 /
        NULLIF(COUNT(DISTINCT CASE WHEN month_offset = 0 THEN user_id END), 0), 1) AS m3_retention_pct
FROM cohort_data
GROUP BY cohort_month
ORDER BY cohort_month;
