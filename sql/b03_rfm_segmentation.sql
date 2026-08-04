-- 03. RFM用户价值分层
-- 说明：基于最近购买时间(R)、购买频率(F)、消费金额(M)进行用户分层
-- R: 30天内=5分, 30-60天=4分, 60-90天=3分, 90天以上=2分
-- F: 按购买次数五等分
-- M: 按消费金额五等分
WITH rfm_raw AS (
    SELECT
        o.user_id,
        DATEDIFF('2024-12-31', MAX(o.order_date)) AS recency,
        COUNT(o.order_id) AS frequency,
        ROUND(SUM(o.amount), 2) AS monetary
    FROM orders o
    WHERE o.status = 'paid'
    GROUP BY o.user_id
),
rfm_scored AS (
    SELECT
        user_id,
        recency,
        frequency,
        monetary,
        CASE
            WHEN recency <= 30 THEN 5
            WHEN recency <= 60 THEN 4
            WHEN recency <= 90 THEN 3
            ELSE 2
        END AS r_score,
        NTILE(5) OVER (ORDER BY frequency ASC) AS f_score,
        NTILE(5) OVER (ORDER BY monetary ASC) AS m_score
    FROM rfm_raw
)
SELECT
    CASE
        WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN '重要价值用户'
        WHEN r_score >= 4 AND f_score < 4 THEN '新用户/潜力用户'
        WHEN r_score < 4 AND f_score >= 4 AND m_score >= 4 THEN '重要保持用户'
        WHEN r_score < 4 AND f_score < 4 AND m_score >= 4 THEN '重要挽留用户'
        WHEN r_score < 3 AND f_score < 3 THEN '一般挽留用户'
        ELSE '一般维持用户'
    END AS user_segment,
    COUNT(*) AS user_count,
    ROUND(AVG(recency), 1) AS avg_recency_days,
    ROUND(AVG(frequency), 1) AS avg_frequency,
    ROUND(AVG(monetary), 2) AS avg_monetary,
    ROUND(SUM(monetary), 2) AS total_monetary
FROM rfm_scored
GROUP BY
    CASE
        WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN '重要价值用户'
        WHEN r_score >= 4 AND f_score < 4 THEN '新用户/潜力用户'
        WHEN r_score < 4 AND f_score >= 4 AND m_score >= 4 THEN '重要保持用户'
        WHEN r_score < 4 AND f_score < 4 AND m_score >= 4 THEN '重要挽留用户'
        WHEN r_score < 3 AND f_score < 3 THEN '一般挽留用户'
        ELSE '一般维持用户'
    END
ORDER BY total_monetary DESC;
