-- 10. 城市消费力排行
-- 说明：各城市的用户数、消费总额、客单价、人均购买次数
SELECT
    u.city,
    COUNT(DISTINCT u.user_id) AS total_users,
    COUNT(DISTINCT o.user_id) AS paying_users,
    ROUND(COUNT(DISTINCT o.user_id) * 100.0 /
        NULLIF(COUNT(DISTINCT u.user_id), 0), 2) AS payment_conversion_pct,
    COUNT(o.order_id) AS order_cnt,
    ROUND(SUM(o.amount), 2) AS total_sales,
    ROUND(SUM(o.amount) / NULLIF(COUNT(o.order_id), 0), 2) AS aov,
    ROUND(SUM(o.amount) / COUNT(DISTINCT o.user_id), 2) AS arppu
FROM users u
LEFT JOIN orders o ON u.user_id = o.user_id AND o.status = 'paid'
GROUP BY u.city
ORDER BY total_sales DESC;
