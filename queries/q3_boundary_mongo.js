// Q3: Boundary Events (Index Only Scan test)
printjson(db.events.aggregate([
  {
    $group: {
      _id: "$user_id",
      first_event: { $min: "$created_at" },
      last_event: { $max: "$created_at" }
    }
  }
]).toArray());
