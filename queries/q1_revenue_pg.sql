-- Q1: 7-Day Rolling Average Revenue
WITH DailyRevenue AS (
    SELECT 
        DATE(created_at) as event_date,
        SUM((payload->>'amount')::numeric) as daily_revenue
    FROM events
    WHERE event_type = 'purchase'
    GROUP BY DATE(created_at)
)
SELECT 
    event_date,
    AVG(daily_revenue) OVER (
        ORDER BY event_date
        ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
    ) as rolling_7d_avg_revenue
FROM DailyRevenue
ORDER BY event_date DESC;
