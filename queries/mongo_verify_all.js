// Q1: 7-Day Rolling Average Revenue
print("=== Q1: 7-Day Rolling Average Revenue (sample) ===");
var q1 = db.revenue_stats.aggregate([
  { $group: { _id: { $dateTrunc: { date: "$created_at", unit: "day" } }, daily_total: { $sum: "$amount" } } },
  { $setWindowFields: { partitionBy: null, sortBy: { _id: 1 }, output: { rolling_7d_avg_revenue: { $avg: "$daily_total", window: { documents: [-6, "current"] } } } } },
  { $project: { event_date: { $dateToString: { format: "%Y-%m-%d", date: "$_id" } }, rolling_7d_avg_revenue: 1, _id: 0 } },
  { $sort: { event_date: -1 } },
  { $limit: 5 }
]).toArray();
q1.forEach(function(d) { print("  date=" + d.event_date + " rolling_7d_avg_revenue=" + d.rolling_7d_avg_revenue.toFixed(2)); });

// Q2: Cohort Top Performers
print("\n=== Q2: Cohort Top Performers (top 3 per cohort, first 2 cohorts) ===");
var q2 = db.events.aggregate([
  { $group: { _id: { cohort_month: "$cohort_month", user_id: "$user_id" }, event_count: { $sum: 1 } } },
  { $sort: { event_count: -1 } },
  { $group: { _id: "$_id.cohort_month", top_users: { $push: { user_id: "$_id.user_id", event_count: "$event_count" } } } },
  { $project: { cohort_month: "$_id", top_users: { $slice: ["$top_users", 3] }, _id: 0 } },
  { $sort: { cohort_month: 1 } },
  { $limit: 2 }
]).toArray();
printjson(q2);

// Q3: Boundary Events
print("\n=== Q3: Boundary Events (first/last per user) ===");
var q3 = db.events.aggregate([
  { $group: { _id: "$user_id", first_event: { $min: "$created_at" }, last_event: { $max: "$created_at" } } },
  { $limit: 5 }
]).toArray();
q3.forEach(function(d) { print("  user=" + d._id + " first=" + d.first_event + " last=" + d.last_event); });

// Q4: Churn Risk
print("\n=== Q4: Churn Risk (users with declining sessions, sample 5) ===");
var q4 = db.events.aggregate([
  { $match: { created_at: { $gte: new Date(Date.now() - 14 * 24 * 60 * 60 * 1000) } } },
  { $group: { _id: { user_id: "$user_id", session_id: "$session_id" }, created_at: { $min: "$created_at" } } },
  { $group: { _id: "$_id.user_id", last_7d: { $sum: { $cond: [{ $gte: ["$created_at", new Date(Date.now() - 7 * 24 * 60 * 60 * 1000)] }, 1, 0] } }, prev_7d: { $sum: { $cond: [{ $lt: ["$created_at", new Date(Date.now() - 7 * 24 * 60 * 60 * 1000)] }, 1, 0] } } } },
  { $match: { $expr: { $lt: ["$last_7d", "$prev_7d"] } } },
  { $limit: 5 }
]).toArray();
q4.forEach(function(d) { print("  user=" + d._id + " last_7d=" + d.last_7d + " prev_7d=" + d.prev_7d); });

// Q5: Revenue Contribution
print("\n=== Q5: Revenue Contribution (sample) ===");
var q5 = db.events.aggregate([
  { $match: { event_type: "purchase" } },
  { $setWindowFields: { partitionBy: "$user_id", output: { lifetime_spend: { $sum: "$payload.amount" } } } },
  { $project: { user_id: 1, amount: "$payload.amount", lifetime_share: { $divide: ["$payload.amount", "$lifetime_spend"] } } },
  { $limit: 5 }
]).toArray();
q5.forEach(function(d) { print("  user=" + d.user_id + " amount=" + d.amount + " share=" + d.lifetime_share.toFixed(4)); });

print("\n=== All MongoDB queries executed successfully! ===");
