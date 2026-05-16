// Q2: Cohort Top Performers
printjson(db.events.aggregate([
  {
    $group: {
      _id: { cohort_month: "$cohort_month", user_id: "$user_id" },
      event_count: { $sum: 1 }
    }
  },
  {
    $sort: { event_count: -1 }
  },
  {
    $group: {
      _id: "$_id.cohort_month",
      top_users: {
        $push: {
          user_id: "$_id.user_id",
          event_count: "$event_count"
        }
      }
    }
  },
  {
    $project: {
      cohort_month: "$_id",
      top_users: { $slice: ["$top_users", 10] },
      _id: 0
    }
  },
  {
    $unwind: { path: "$top_users", includeArrayIndex: "rank" }
  },
  {
    $project: {
      cohort_month: 1,
      user_id: "$top_users.user_id",
      event_count: "$top_users.event_count",
      rank: { $add: ["$rank", 1] }
    }
  },
  {
    $sort: { cohort_month: 1, rank: 1 }
  }
]).toArray());
