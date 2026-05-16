// Q4: Churn Risk
printjson(db.events.aggregate([
  {
    $match: {
      created_at: { $gte: new Date(Date.now() - 14 * 24 * 60 * 60 * 1000) }
    }
  },
  {
    $group: {
      _id: { user_id: "$user_id", session_id: "$session_id" },
      created_at: { $min: "$created_at" }
    }
  },
  {
    $group: {
      _id: "$_id.user_id",
      last_7d_sessions: {
        $sum: {
          $cond: [{ $gte: ["$created_at", new Date(Date.now() - 7 * 24 * 60 * 60 * 1000)] }, 1, 0]
        }
      },
      prev_7d_sessions: {
        $sum: {
          $cond: [{ $lt: ["$created_at", new Date(Date.now() - 7 * 24 * 60 * 60 * 1000)] }, 1, 0]
        }
      }
    }
  },
  {
    $match: {
      $expr: { $lt: ["$last_7d_sessions", "$prev_7d_sessions"] }
    }
  }
]).toArray());
