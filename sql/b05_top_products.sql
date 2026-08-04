-- 05. 热销商品TOP20
-- 说明：按销售额和销量两个维度统计TOP20商品
SELECT
    p.product_id,
    p.category,
    p.sub_category,
    p.brand,
    p.price,
    COUNT(o.order_id) AS order_cnt,
    SUM(o.quantity) AS total_qty,
    ROUND(SUM(o.amount), 2) AS total_sales
FROM orders o
JOIN products p ON o.product_id = p.product_id
WHERE o.status = 'paid'
GROUP BY p.product_id, p.category, p.sub_category, p.brand, p.price
ORDER BY total_sales DESC
LIMIT 20;
