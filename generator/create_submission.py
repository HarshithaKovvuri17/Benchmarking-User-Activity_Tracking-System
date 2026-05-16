import json

submission = {
  "db_ports": {"postgres": 5432, "mongodb": 27017},
  "test_user_id": "00000000-0000-0000-0000-000000000001",
  "total_event_count": 5000000
}

with open("submission.json", "w") as f:
    json.dump(submission, f, indent=2)
