-- 02. GMV与日均订单金额
-- 说明：按日统计成交总额(GMV)、订单量、客单价，反映平台经营状况
SELECT
    order_date,
    COUNT(*) AS order_cnt,
    ROUND(SUM(amount), 2) AS gmv,
    ROUND(SUM(amount) / COUNT(*), 2) AS aov,
    COUNT(DISTINCT user_id) AS paying_users,
    ROUND(SUM(amount) / COUNT(DISTINCT user_id), 2) AS arppu
FROM orders
WHERE status = 'paid'
GROUP BY order_date
ORDER BY order_date;
