// mongo_migration.js
var r = db.events.updateMany(
  { app_version: { $exists: false } },
  { $set: { app_version: "1.0.0" } }
);
print("MongoDB - Modified: " + r.modifiedCount);
var sample = db.events.findOne({}, { app_version: 1, event_type: 1, _id: 0 });
print("Sample doc: " + JSON.stringify(sample));
