-- 06. 品类销售表现
-- 说明：各品类的GMV、订单量、客单价、浏览量对比
-- 注意：orders 和 user_behavior 必须分别聚合后再 JOIN，否则 product_id 关联会产生扇出(fan-out)，
--       导致每笔订单被该商品的浏览记录数倍乘，所有 SUM/COUNT 指标全部虚高。
WITH order_stats AS (
    SELECT
        p.category,
        COUNT(o.order_id) AS order_cnt,
        SUM(o.quantity) AS total_qty,
        ROUND(SUM(o.amount), 2) AS gmv,
        COUNT(DISTINCT o.user_id) AS buyers
    FROM orders o
    JOIN products p ON o.product_id = p.product_id
    WHERE o.status = 'paid'
    GROUP BY p.category
),
behavior_stats AS (
    SELECT
        p.category,
        SUM(CASE WHEN ub.behavior_type = 'pv' THEN 1 ELSE 0 END) AS pv_cnt,
        SUM(CASE WHEN ub.behavior_type = 'cart' THEN 1 ELSE 0 END) AS cart_cnt
    FROM user_behavior ub
    JOIN products p ON ub.product_id = p.product_id
    GROUP BY p.category
)
SELECT
    os.category,
    os.order_cnt,
    os.total_qty,
    os.gmv,
    ROUND(os.gmv / NULLIF(os.order_cnt, 0), 2) AS aov,
    os.buyers,
    bs.pv_cnt,
    bs.cart_cnt,
    ROUND(bs.cart_cnt * 100.0 /
        NULLIF(bs.pv_cnt, 0), 2) AS pv_cart_pct
FROM order_stats os
LEFT JOIN behavior_stats bs ON os.category = bs.category
ORDER BY os.gmv DESC;
