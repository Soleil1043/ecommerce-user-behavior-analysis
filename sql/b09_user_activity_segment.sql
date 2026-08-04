-- 09. 用户分群行为对比（高活跃 vs 低活跃）
-- 说明：将用户按行为次数分为高/中/低三组，对比各组规模和贡献
WITH user_stats AS (
    SELECT
        ub.user_id,
        COUNT(*) AS behavior_cnt,
        SUM(CASE WHEN ub.behavior_type = 'pv' THEN 1 ELSE 0 END) AS pv_cnt,
        SUM(CASE WHEN ub.behavior_type = 'buy' THEN 1 ELSE 0 END) AS buy_cnt,
        COUNT(DISTINCT ub.product_id) AS unique_products
    FROM user_behavior ub
    GROUP BY ub.user_id
),
user_grouped AS (
    SELECT
        user_id,
        behavior_cnt,
        pv_cnt,
        buy_cnt,
        unique_products,
        CASE
            WHEN behavior_cnt >= 20 THEN '高活跃'
            WHEN behavior_cnt >= 5 THEN '中活跃'
            ELSE '低活跃'
        END AS activity_level
    FROM user_stats
)
SELECT
    activity_level,
    COUNT(*) AS user_count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM user_stats), 1) AS user_pct,
    ROUND(AVG(behavior_cnt), 1) AS avg_behaviors,
    ROUND(AVG(pv_cnt), 1) AS avg_pv,
    ROUND(AVG(buy_cnt), 1) AS avg_buy,
    ROUND(AVG(unique_products), 1) AS avg_products
FROM user_grouped
GROUP BY activity_level
ORDER BY avg_behaviors DESC;
