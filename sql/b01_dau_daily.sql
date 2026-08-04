-- 01. 日活跃用户数(DAU)与日均行为量
-- 说明：统计每日独立活跃用户数和各行为类型数量，观察平台整体活跃趋势
SELECT
    DATE(behavior_time) AS dt,
    COUNT(DISTINCT user_id) AS dau,
    COUNT(*) AS total_behaviors,
    SUM(CASE WHEN behavior_type = 'pv' THEN 1 ELSE 0 END) AS pv_cnt,
    SUM(CASE WHEN behavior_type = 'cart' THEN 1 ELSE 0 END) AS cart_cnt,
    SUM(CASE WHEN behavior_type = 'fav' THEN 1 ELSE 0 END) AS fav_cnt,
    SUM(CASE WHEN behavior_type = 'buy' THEN 1 ELSE 0 END) AS buy_cnt
FROM user_behavior
GROUP BY DATE(behavior_time)
ORDER BY dt;
