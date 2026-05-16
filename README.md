# 🚀 Benchmark User Activity Tracking System

## 📌 Overview

The **Benchmark User Activity Tracking System** is a high-performance benchmarking project designed to compare the capabilities of **PostgreSQL** and **MongoDB** for handling large-scale user activity data.

This project simulates a real-world SaaS platform where millions of user activity events are continuously generated, stored, queried, and analyzed.

The system focuses on:

* High-volume event ingestion
* Real-time analytical processing
* Benchmark execution
* Schema evolution testing
* Database performance comparison
* Query optimization analysis

The project demonstrates how relational databases and document-oriented databases behave under analytical and transactional workloads.

---

# 🎯 Project Objectives

This project was developed to:

✅ Compare PostgreSQL and MongoDB performance

✅ Simulate large-scale user activity tracking

✅ Benchmark analytical query execution

✅ Analyze indexing and optimization strategies

✅ Study schema flexibility and migration handling

✅ Evaluate ingestion throughput and scalability

---

# 🛠️ Technologies Used

| Technology     | Purpose                                |
| -------------- | -------------------------------------- |
| Python         | Data generation & automation           |
| PostgreSQL 15  | Relational database with JSONB support |
| MongoDB 7.0    | Document-oriented NoSQL database       |
| Docker         | Containerization                       |
| Docker Compose | Multi-container orchestration          |
| Faker          | Synthetic dataset generation           |
| Psycopg2       | PostgreSQL connectivity                |
| PyMongo        | MongoDB connectivity                   |
| pgbench        | PostgreSQL benchmarking                |

---

# ✨ What I Have Implemented

## 🔹 1. Synthetic Data Generator

Implemented a Python-based data generation system that:

* Creates realistic user activity events
* Generates millions of records
* Inserts data into PostgreSQL and MongoDB
* Uses batch processing for performance optimization

### Generated Data Includes

* User IDs
* Event Types
* Revenue Data
* Timestamps
* Cohort Information
* Device & Platform Data
* Session Activities

---

## 🔹 2. PostgreSQL Implementation

Implemented:

* Relational schema design
* JSONB support for flexible event payloads
* Composite indexing
* GIN indexing
* Query optimization
* Window function analytics
* Benchmark execution using pgbench

### PostgreSQL Features Used

* JSONB
* Window Functions
* B-Tree Indexes
* GIN Indexes
* Aggregate Functions
* Analytical Queries

---

## 🔹 3. MongoDB Implementation

Implemented:

* Document-based schema
* Time-Series collections
* Aggregation pipelines
* Denormalized event storage
* Replica set configuration
* Schema migration testing

### MongoDB Features Used

* Aggregation Framework
* Time-Series Collections
* Replica Sets
* Embedded Documents
* Flexible Schema Design

---

## 🔹 4. Benchmarking Suite

Implemented benchmark scripts to:

* Measure query execution time
* Compare database performance
* Analyze throughput
* Measure concurrent query handling
* Evaluate scalability

---

## 🔹 5. Schema Migration Testing

Implemented migration experiments to compare:

* Schema flexibility
* Locking behavior
* Migration speed
* Update handling

This demonstrates how PostgreSQL and MongoDB react when new fields are introduced into large datasets.

---

# 🏗️ System Architecture

```
graph TD
    A[Python Data Generator] --> B[PostgreSQL 15]
    A --> C[MongoDB 7.0]

    D[Benchmark Engine] --> B
    D --> C

    E[Query Execution Layer] --> B
    E --> C

    F[Migration Scripts] --> B
    F --> C

    G[Docker Compose] --> A
    G --> B
    G --> C
```

---

# ⚙️ Workflow of the System

```
User Activity Simulation
          ↓
Python Data Generator
          ↓
Data Inserted into PostgreSQL & MongoDB
          ↓
Benchmark Queries Executed
          ↓
Performance Metrics Collected
          ↓
Result Analysis & Comparison
```

---

# 📂 Complete Project Structure

```
Benchmark_User_Activity_Tracking/
│
├── benchmarks/
│   ├── run_benchmarks.py
│   └── report.json
│
├── generator/
│   ├── generator.py
│   ├── create_submission.py
│   ├── migration.py
│   ├── mongo_migration.js
│   ├── Dockerfile
│   └── requirements.txt
│
├── init-scripts/
│   ├── postgres_init.sql
│   └── mongo_setup.sh
│
├── queries/
│   ├── q1_revenue_pg.sql
│   ├── q1_revenue_mongo.js
│   ├── q2_cohort_pg.sql
│   ├── q2_cohort_mongo.js
│   ├── q3_boundary_pg.sql
│   ├── q3_boundary_mongo.js
│   ├── q4_churn_pg.sql
│   ├── q4_churn_mongo.js
│   ├── q5_contribution_pg.sql
│   ├── q5_contribution_mongo.js
│   └── mongo_verify_all.js
│
├── docker-compose.yml
├── run_tests.py
├── submission.json
├── README.md
└── .env.example
```

---

# 📁 Folder Explanation

| Folder/File        | Description                               |
| ------------------ | ----------------------------------------- |
| benchmarks/        | Benchmark execution and reports           |
| generator/         | Synthetic data generation scripts         |
| init-scripts/      | Database initialization scripts           |
| queries/           | PostgreSQL and MongoDB analytical queries |
| docker-compose.yml | Multi-container orchestration             |
| run_tests.py       | Testing automation                        |
| submission.json    | Submission metadata                       |

---

# 🔍 Benchmark Queries Implemented

## ✅ Query 1: Revenue Analytics

* Rolling revenue calculations
* Window function analysis
* Time-series aggregation

---

## ✅ Query 2: Cohort Analysis

* User cohort tracking
* Top performer identification
* Retention analysis

---

## ✅ Query 3: Boundary Event Detection

* First event tracking
* Last event tracking
* Timestamp analytics

---

## ✅ Query 4: Churn Detection

* Inactive user analysis
* Retention monitoring
* Activity gap identification

---

## ✅ Query 5: User Contribution Analysis

* Revenue contribution tracking
* User segmentation
* Aggregated analytics

---

# 🧪 Testing

## ✅ Environment Setup Testing

Verified:

* Docker container creation
* PostgreSQL initialization
* MongoDB replica setup
* Network communication

---

## ✅ Data Generation Testing

Verified:

* Bulk record insertion
* Synthetic dataset generation
* Batch processing functionality
* Error-free inserts

---

## ✅ Query Testing

Verified:

* PostgreSQL query execution
* MongoDB aggregation execution
* Correct analytical outputs
* Optimized query performance

---

## ✅ Benchmark Testing

Verified:

* Concurrent query execution
* Throughput measurement
* Response time collection
* Report generation

---

## ✅ Migration Testing

Verified:

* Schema update handling
* Migration execution
* Locking behavior analysis
* Database flexibility comparison

---

# ▶️ How to Run the Project

## Step 1: Clone Repository

```bash
git clone <https://github.com/HarshithaKovvuri17/Benchmarking-User-Activity_Tracking-System.git>
cd Benchamark_User_Activity_Tracking
```
---

## Step 2: Start Docker Containers

```bash
docker-compose up -d --build
```

---

## Step 3: Monitor Data Generation

```bash
docker logs -f app
```

---

## Step 4: Run Benchmark Scripts

```bash
docker exec -it app python ../benchmarks/run_benchmarks.py
```

---

# 📊 Expected Output

The system generates:

* Benchmark reports
* Query execution statistics
* Throughput analysis
* Comparative database metrics
* Performance summaries

Example:

```{
  "postgresql": {
    "query_time": "120ms",
    "throughput": "High"
  },
  "mongodb": {
    "query_time": "95ms",
    "throughput": "Very High"
  }
}
```

---

# 📈 Key Learning Outcomes

Through this project, I learned:

* Database benchmarking techniques
* PostgreSQL optimization
* MongoDB aggregation pipelines
* Docker orchestration
* Large-scale data generation
* Query performance analysis
* Schema migration strategies
* Real-world analytical workloads

---

# ✅ Conclusion

The **Benchmark User Activity Tracking System** successfully demonstrates the strengths and limitations of PostgreSQL and MongoDB in handling large-scale analytical workloads.

### PostgreSQL Strengths

* Excellent relational consistency
* Powerful analytical queries
* Advanced indexing support
* Strong transactional reliability

### MongoDB Strengths

* Flexible schema design
* Faster document-based scaling
* Efficient denormalized reads
* Better schema evolution handling

This project provides a practical understanding of how modern databases behave in real-world SaaS analytics systems and helps identify the right database choice based on workload requirements.

---

# 👨‍💻 Author

**Kovvuri Harshitha**
- Email: harshitahanisha@gmail.com
- Github Url: https://github.com/HarshithaKovvuri17/Benchmarking-User-Activity_Tracking-System.git

Benchmarking User Activity Tracking Project
