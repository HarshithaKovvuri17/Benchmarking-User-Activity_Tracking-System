-- Q5: Revenue Contribution
SELECT 
    event_id,
    user_id,
    (payload->>'amount')::numeric as amount,
    (payload->>'amount')::numeric / SUM((payload->>'amount')::numeric) OVER (PARTITION BY user_id) as lifetime_share
FROM events
WHERE event_type = 'purchase';
