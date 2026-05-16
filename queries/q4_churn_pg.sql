-- Q4: Churn Risk
WITH user_sessions AS (
    SELECT 
        user_id,
        SUM(CASE WHEN start_time >= CURRENT_DATE - INTERVAL '7 days' THEN 1 ELSE 0 END) as last_7d_sessions,
        SUM(CASE WHEN start_time >= CURRENT_DATE - INTERVAL '14 days' AND start_time < CURRENT_DATE - INTERVAL '7 days' THEN 1 ELSE 0 END) as prev_7d_sessions
    FROM sessions
    WHERE start_time >= CURRENT_DATE - INTERVAL '14 days'
    GROUP BY user_id
)
SELECT user_id, last_7d_sessions, prev_7d_sessions
FROM user_sessions
WHERE last_7d_sessions < prev_7d_sessions;
