-- Q3: Boundary Events (Index Only Scan test)
SELECT 
    user_id, 
    MIN(created_at) as first_event, 
    MAX(created_at) as last_event
FROM events
GROUP BY user_id;
