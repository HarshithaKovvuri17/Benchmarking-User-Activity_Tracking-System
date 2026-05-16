-- Q2: Cohort Top Performers
WITH UserEventCounts AS (
    SELECT 
        u.cohort_month,
        e.user_id,
        COUNT(e.event_id) as event_count
    FROM events e
    JOIN users u ON e.user_id = u.user_id
    GROUP BY u.cohort_month, e.user_id
),
RankedUsers AS (
    SELECT 
        cohort_month,
        user_id,
        event_count,
        RANK() OVER (PARTITION BY cohort_month ORDER BY event_count DESC) as rank
    FROM UserEventCounts
)
SELECT * FROM RankedUsers WHERE rank <= 10
ORDER BY cohort_month, rank;
