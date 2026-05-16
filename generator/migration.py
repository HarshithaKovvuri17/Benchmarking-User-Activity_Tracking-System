import os
import psycopg2
from pymongo import MongoClient
import time
import json

POSTGRES_URL = os.environ.get("POSTGRES_URL", "postgresql://postgres:postgres@localhost:5432/activity_db")
MONGO_URL = os.environ.get("MONGO_URL", "mongodb://mongodb:27017/")
MONGO_DB_NAME = os.environ.get("MONGO_DB", "activity_db")

def run_pg_migration():
    conn = psycopg2.connect(POSTGRES_URL)
    conn.autocommit = True
    cur = conn.cursor()
    
    start_time = time.time()
    # Add column with default value
    cur.execute("ALTER TABLE events ADD COLUMN IF NOT EXISTS app_version VARCHAR DEFAULT '1.0.0';")
    end_time = time.time()
    
    conn.close()
    return end_time - start_time

def run_mongo_migration():
    client = MongoClient(MONGO_URL)
    db = client[MONGO_DB_NAME]
    
    start_time = time.time()
    result = db.events.update_many(
        {"app_version": {"$exists": False}},
        {"$set": {"app_version": "1.0.0"}}
    )
    end_time = time.time()
    
    client.close()
    return end_time - start_time

if __name__ == "__main__":
    print("Starting Postgres Schema Migration...")
    pg_time = run_pg_migration()
    print(f"Postgres Migration Time: {pg_time:.2f} seconds")
    
    print("Starting MongoDB Schema Migration...")
    mongo_time = run_mongo_migration()
    print(f"MongoDB Migration Time: {mongo_time:.2f} seconds")
    
    with open("../benchmarks/migration_results.json", "w") as f:
        json.dump({"pg_migration_s": pg_time, "mongo_migration_s": mongo_time}, f)
