-- 08. 复购率分析
-- 说明：统计购买2次及以上的用户占比，按月追踪复购率变化
WITH monthly_purchases AS (
    SELECT
        DATE_FORMAT(order_date, '%Y-%m') AS month,
        user_id,
        COUNT(order_id) AS order_cnt
    FROM orders
    WHERE status = 'paid'
    GROUP BY DATE_FORMAT(order_date, '%Y-%m'), user_id
)
SELECT
    month,
    COUNT(*) AS total_buyers,
    SUM(CASE WHEN order_cnt >= 2 THEN 1 ELSE 0 END) AS repeat_buyers,
    ROUND(SUM(CASE WHEN order_cnt >= 2 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS repeat_user_pct,
    ROUND(AVG(order_cnt), 2) AS avg_orders_per_user
FROM monthly_purchases
GROUP BY month
ORDER BY month;
