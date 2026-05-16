// Q1: 7-Day Rolling Average Revenue (Optimized for revenue_stats Time-Series collection)
printjson(db.revenue_stats.aggregate([
  {
    $group: {
      _id: {
        $dateTrunc: { date: "$created_at", unit: "day" }
      },
      daily_total: { $sum: "$amount" }
    }
  },
  {
    $setWindowFields: {
      partitionBy: null,
      sortBy: { _id: 1 },
      output: {
        rolling_7d_avg_revenue: {
          $avg: "$daily_total",
          window: {
            documents: [-6, "current"]
          }
        }
      }
    }
  },
  {
    $project: {
      event_date: { $dateToString: { format: "%Y-%m-%d", date: "$_id" } },
      rolling_7d_avg_revenue: 1,
      _id: 0
    }
  },
  {
    $sort: { event_date: -1 }
  }
]).toArray());
