import os
import uuid
import random
import json
import sys
import traceback
from datetime import datetime, timedelta
import psycopg2
from psycopg2.extras import execute_values
from pymongo import MongoClient, WriteConcern
from faker import Faker
import time
import gc

fake = Faker()
Faker.seed(42)
random.seed(42)

POSTGRES_URL = os.environ.get("POSTGRES_URL", "postgresql://postgres:postgres@postgres:5432/activity_db")
MONGO_URL    = os.environ.get("MONGO_URL", "mongodb://mongodb:27017/")
MONGO_DB_NAME = os.environ.get("MONGO_DB", "activity_db")

NUM_USERS    = int(os.environ.get("NUM_USERS",    1000))
NUM_SESSIONS = int(os.environ.get("NUM_SESSIONS", 5000))
PG_BATCH     = int(os.environ.get("BATCH_SIZE",   50000))
MG_BATCH     = 5000    # Small Mongo batch — avoids memory spikes in WSL2
STREAM_CHUNK = 50000   # Process sessions in small chunks to cap RAM usage

# Seeded test user for automated verification
TEST_USER_ID = "00000000-0000-0000-0000-000000000001"

# ─── DB connections ───────────────────────────────────────────────────────────

def connect_pg():
    for attempt in range(10):
        try:
            conn = psycopg2.connect(POSTGRES_URL)
            conn.autocommit = False
            print("  [PG] Connected.")
            return conn
        except Exception as e:
            print(f"  [PG] Attempt {attempt+1}/10 failed: {e}")
            time.sleep(3)
    raise RuntimeError("Could not connect to PostgreSQL after 10 attempts.")

def connect_mongo():
    for attempt in range(10):
        try:
            client = MongoClient(
                MONGO_URL,
                serverSelectionTimeoutMS=10000,
                connectTimeoutMS=10000,
                socketTimeoutMS=60000,
            )
            client.admin.command("ping")
            print("  [Mongo] Connected.")
            return client
        except Exception as e:
            print(f"  [Mongo] Attempt {attempt+1}/10 failed: {e}")
            time.sleep(3)
    raise RuntimeError("Could not connect to MongoDB after 10 attempts.")

# ─── Pre-generated payloads (module-level, shared across calls) ───────────────

PRE_GENERATED_URIS = [
    f"/{random.choice(['home','products','checkout','login','about','blog','dashboard'])}/{random.randint(1,100)}"
    for _ in range(200)
]
PRE_PAGE_VIEWS  = [{"url": random.choice(PRE_GENERATED_URIS), "load_time_ms": random.randint(50, 1500)} for _ in range(500)]
PRE_PURCHASES   = [{"product_id": f"sku_{random.randint(100,999)}", "amount": round(random.uniform(9.99,499.99),2), "currency":"USD"} for _ in range(500)]
PRE_CLICKS      = [{"element_id": f"btn_{random.randint(1,50)}", "x": random.randint(0,1920), "y": random.randint(0,1080)} for _ in range(500)]
PRE_JSON_PV     = [json.dumps(p) for p in PRE_PAGE_VIEWS]
PRE_JSON_PU     = [json.dumps(p) for p in PRE_PURCHASES]
PRE_JSON_CL     = [json.dumps(p) for p in PRE_CLICKS]
E_TYPES         = ["page_view"]*60 + ["purchase"]*10 + ["click"]*30


# ─── Core streaming ingestor (single-threaded, low RAM) ──────────────────────

def ingest_sessions_to_pg(sessions_chunk, pg_cur, pg_conn):
    """Stream one chunk of sessions into PostgreSQL. Returns event count."""
    batch = []
    total = 0
    for sess in sessions_chunk:
        num_ev = random.randint(2, 8)
        t = sess["start_time"]
        for _ in range(num_ev):
            t += timedelta(seconds=random.randint(1, 120))
            eid   = uuid.uuid4().hex
            etype = random.choice(E_TYPES)
            if etype == "page_view":
                idx = random.randint(0, 499); payload_str = PRE_JSON_PV[idx]
            elif etype == "purchase":
                idx = random.randint(0, 499); payload_str = PRE_JSON_PU[idx]
            else:
                idx = random.randint(0, 499); payload_str = PRE_JSON_CL[idx]
            batch.append((eid, sess["session_id"], sess["user_id"], etype, t, payload_str))
            total += 1
            if len(batch) >= PG_BATCH:
                execute_values(pg_cur,
                    "INSERT INTO events (event_id,session_id,user_id,event_type,created_at,payload) VALUES %s",
                    batch, page_size=10000)
                pg_conn.commit()
                batch = []
                print(f"  [{datetime.now().strftime('%H:%M:%S')}] PG Flushed ({total:,} events so far)", flush=True)
    if batch:
        execute_values(pg_cur,
            "INSERT INTO events (event_id,session_id,user_id,event_type,created_at,payload) VALUES %s",
            batch, page_size=10000)
        pg_conn.commit()
    return total


def ingest_sessions_to_mongo(sessions_chunk, db):
    """Stream one chunk of sessions into MongoDB. Returns event count."""
    ev_coll  = db.events.with_options(write_concern=WriteConcern(w=0))
    rev_coll = db.revenue_stats.with_options(write_concern=WriteConcern(w=0))
    mg_batch = []
    rv_batch = []
    total    = 0
    for sess in sessions_chunk:
        num_ev = random.randint(2, 8)
        t = sess["start_time"]
        for _ in range(num_ev):
            t += timedelta(seconds=random.randint(1, 120))
            eid   = uuid.uuid4().hex
            etype = random.choice(E_TYPES)
            if etype == "page_view":
                idx = random.randint(0, 499); payload_dict = PRE_PAGE_VIEWS[idx]
            elif etype == "purchase":
                idx = random.randint(0, 499); payload_dict = PRE_PURCHASES[idx]
            else:
                idx = random.randint(0, 499); payload_dict = PRE_CLICKS[idx]
            mg_batch.append({
                "_id": eid,
                "session_id": sess["session_id"],
                "user_id":    sess["user_id"],
                "event_type": etype,
                "created_at": t,
                "payload":    payload_dict,
                "cohort_month": sess["cohort_month"],
                "device_type":  sess["device_type"],
            })
            if etype == "purchase":
                rv_batch.append({
                    "user_id":    sess["user_id"],
                    "created_at": t,
                    "amount":     payload_dict["amount"],
                    "product_id": payload_dict["product_id"],
                })
            total += 1
            if len(mg_batch) >= MG_BATCH:
                try:
                    ev_coll.insert_many(mg_batch, ordered=False)
                    if rv_batch:
                        rev_coll.insert_many(rv_batch, ordered=False)
                    print(f"  [{datetime.now().strftime('%H:%M:%S')}] Mongo Flushed ({total:,} events so far)", flush=True)
                except Exception as e:
                    print(f"  [Mongo] Insert error (continuing): {e}")
                mg_batch = []
                rv_batch = []
    if mg_batch:
        try:
            ev_coll.insert_many(mg_batch, ordered=False)
            if rv_batch:
                rev_coll.insert_many(rv_batch, ordered=False)
        except Exception as e:
            print(f"  [Mongo] Final flush error: {e}")
    return total


# ─── Main ─────────────────────────────────────────────────────────────────────

def main():
    print("=" * 55)
    print("  Activity Tracking - Data Generator")
    print("=" * 55)

    # ── 1. Connect ────────────────────────────────────────────────────────────
    print("\n[1/5] Connecting to databases...")
    pg_conn = connect_pg()
    pg_cur  = pg_conn.cursor()
    mongo_client = connect_mongo()
    db = mongo_client[MONGO_DB_NAME]

    # ── 2. Reset / Init ───────────────────────────────────────────────────────
    print("\n[2/5] Resetting schema...")
    print("  [PG] Enabling UNLOGGED mode and disabling constraints...")
    pg_cur.execute("TRUNCATE users CASCADE;")
    pg_cur.execute("ALTER TABLE events SET UNLOGGED;")
    pg_cur.execute("ALTER TABLE sessions SET UNLOGGED;")
    pg_cur.execute("ALTER TABLE sessions DISABLE TRIGGER ALL;")
    pg_cur.execute("ALTER TABLE events DISABLE TRIGGER ALL;")
    pg_cur.execute("DROP INDEX IF EXISTS idx_events_user_time;")
    pg_cur.execute("DROP INDEX IF EXISTS idx_events_payload;")
    pg_cur.execute("DROP INDEX IF EXISTS idx_sessions_user_start;")
    pg_conn.commit()

    db.events.drop()
    db.revenue_stats.drop()
    print("  [Mongo] Collections reset.")

    # ── 3. Users ──────────────────────────────────────────────────────────────
    print(f"\n[3/5] Generating {NUM_USERS:,} users...")
    now        = datetime.utcnow()
    start_date = now - timedelta(days=365)
    delta_year = int((now - start_date).total_seconds())

    users        = []
    pg_user_rows = []
    for i in range(NUM_USERS):
        uid    = TEST_USER_ID if i == 0 else uuid.uuid4().hex
        signup = start_date + timedelta(seconds=random.randint(0, delta_year))
        cohort = signup.strftime("%Y-%m")
        email  = f"user_{uid[:8]}_{i}@example.com"
        users.append({"user_id": uid, "email": email, "cohort_month": cohort, "signup_date": signup})
        pg_user_rows.append((uid, email, cohort, signup))

    for i in range(0, len(pg_user_rows), 10000):
        execute_values(pg_cur,
            "INSERT INTO users (user_id, email, cohort_month, signup_date) VALUES %s",
            pg_user_rows[i:i+10000], page_size=10000)
    pg_conn.commit()
    print(f"  Inserted {NUM_USERS:,} users into PostgreSQL.")
    del pg_user_rows  # free RAM

    # ── 4. Sessions ───────────────────────────────────────────────────────────
    print(f"\n[4/5] Generating {NUM_SESSIONS:,} sessions...")
    sessions        = []
    pg_session_rows = []
    for _ in range(NUM_SESSIONS):
        u      = random.choice(users)
        delta  = int((now - u["signup_date"]).total_seconds())
        st     = u["signup_date"] + timedelta(seconds=random.randint(0, max(1, delta)))
        sid    = uuid.uuid4().hex
        device = random.choice(["mobile", "desktop", "tablet"])
        sessions.append({
            "session_id":   sid,
            "user_id":      u["user_id"],
            "device_type":  device,
            "start_time":   st,
            "cohort_month": u["cohort_month"],
        })
        pg_session_rows.append((sid, u["user_id"], device, st))

    for i in range(0, len(pg_session_rows), 10000):
        execute_values(pg_cur,
            "INSERT INTO sessions (session_id, user_id, device_type, start_time) VALUES %s",
            pg_session_rows[i:i+10000], page_size=10000)
    pg_conn.commit()
    print(f"  Inserted {NUM_SESSIONS:,} sessions into PostgreSQL.")
    del pg_session_rows
    gc.collect()

    # ── 5A. PostgreSQL events (single-threaded, streamed) ─────────────────────
    print(f"\n[5/5] Phase A: Populating PostgreSQL (streaming, batch={PG_BATCH:,})...")
    pg_total = 0
    for i in range(0, len(sessions), STREAM_CHUNK):
        chunk = sessions[i:i + STREAM_CHUNK]
        pg_total += ingest_sessions_to_pg(chunk, pg_cur, pg_conn)
        print(f"  [PG] Stream chunk done — {i+len(chunk):,}/{NUM_SESSIONS:,} sessions processed.", flush=True)
    print(f"  [PG] ✅ Total events inserted: {pg_total:,}")

    pg_cur.close()
    pg_conn.close()
    gc.collect()
    print("  [PG] Connection closed. RAM freed.")

    # ── 5B. MongoDB events (single-threaded, streamed, w=0) ───────────────────
    print(f"\n[5/5] Phase B: Populating MongoDB (streaming, batch={MG_BATCH:,}, w=0)...")
    mg_total = 0
    for i in range(0, len(sessions), STREAM_CHUNK):
        chunk = sessions[i:i + STREAM_CHUNK]
        mg_total += ingest_sessions_to_mongo(chunk, db)
        print(f"  [Mongo] Stream chunk done — {i+len(chunk):,}/{NUM_SESSIONS:,} sessions processed.", flush=True)
    print(f"  [Mongo] ✅ Total events inserted: {mg_total:,}")

    mongo_client.close()
    gc.collect()
    print("  [Mongo] Connection closed. RAM freed.")

    # ── Summary ───────────────────────────────────────────────────────────────
    print(f"\n\n{'='*55}")
    print(f"  ✅ Done! PG={pg_total:,} events | Mongo={mg_total:,} events")
    print(f"{'='*55}\n")

    # ── Post-Processing: Rebuild indexes ──────────────────────────────────────
    print("\n[Post-Processing] Rebuilding indexes and constraints...")
    pg_conn = connect_pg()
    pg_cur  = pg_conn.cursor()
    pg_cur.execute("ALTER TABLE sessions ENABLE TRIGGER ALL;")
    pg_cur.execute("ALTER TABLE events ENABLE TRIGGER ALL;")
    # Must set sessions LOGGED before events (events has FK → sessions)
    pg_cur.execute("ALTER TABLE sessions SET LOGGED;")
    pg_cur.execute("ALTER TABLE events SET LOGGED;")
    pg_cur.execute("CREATE INDEX IF NOT EXISTS idx_events_user_time ON events (user_id, created_at);")
    pg_cur.execute("CREATE INDEX IF NOT EXISTS idx_events_payload ON events USING gin (payload jsonb_path_ops);")
    pg_cur.execute("CREATE INDEX IF NOT EXISTS idx_sessions_user_start ON sessions (user_id, start_time);")
    pg_conn.commit()
    pg_cur.close()
    pg_conn.close()
    print("  [PG] Indexes and constraints rebuilt.")

    mongo_client = connect_mongo()
    db = mongo_client[MONGO_DB_NAME]
    db.events.create_index([("user_id", 1), ("created_at", -1)])
    mongo_client.close()
    print("  [Mongo] Indexes rebuilt.")

    print("\n✅ System ready for analytical queries.")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("\n❌ Generator crashed with error:")
        traceback.print_exc()
        sys.exit(1)
