-- 07. 小时级行为分布
-- 说明：统计每个时段各行为类型的数量，找出用户活跃高峰时段
SELECT
    HOUR(behavior_time) AS hour,
    SUM(CASE WHEN behavior_type = 'pv' THEN 1 ELSE 0 END) AS pv_cnt,
    SUM(CASE WHEN behavior_type = 'fav' THEN 1 ELSE 0 END) AS fav_cnt,
    SUM(CASE WHEN behavior_type = 'cart' THEN 1 ELSE 0 END) AS cart_cnt,
    SUM(CASE WHEN behavior_type = 'buy' THEN 1 ELSE 0 END) AS buy_cnt,
    COUNT(DISTINCT user_id) AS active_users
FROM user_behavior
GROUP BY HOUR(behavior_time)
ORDER BY hour;
