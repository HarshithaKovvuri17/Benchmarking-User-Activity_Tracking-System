// Q5: Revenue Contribution
printjson(db.events.aggregate([
  {
    $match: { event_type: "purchase" }
  },
  {
    $setWindowFields: {
      partitionBy: "$user_id",
      output: {
        lifetime_spend: { $sum: "$payload.amount" }
      }
    }
  },
  {
    $project: {
      event_id: "$_id",
      user_id: 1,
      amount: "$payload.amount",
      lifetime_share: { $divide: ["$payload.amount", "$lifetime_spend"] }
    }
  }
]).toArray());
