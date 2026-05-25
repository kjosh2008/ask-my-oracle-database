import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

conn = psycopg2.connect(
    host="34.19.137.246",
    port=5432,
    database="companydb",
    user="appuser",
    password="Welcome1"
)
cursor = conn.cursor()
print("🐘 Connected to PostgreSQL!\n")

# ── Drop existing tables ───────────────────────────────────────────────────
print("🗑️  Dropping existing tables...")
cursor.execute("""
    DROP TABLE IF EXISTS employee_projects CASCADE;
    DROP TABLE IF EXISTS performance_reviews CASCADE;
    DROP TABLE IF EXISTS salary_history CASCADE;
    DROP TABLE IF EXISTS employees CASCADE;
    DROP TABLE IF EXISTS projects CASCADE;
    DROP TABLE IF EXISTS departments CASCADE;
    DROP TABLE IF EXISTS jobs CASCADE;
""")
conn.commit()
print("✅ Tables dropped!")

# ── Create tables ──────────────────────────────────────────────────────────
print("\n📋 Creating tables...")

cursor.execute("""
CREATE TABLE departments (
    dept_id     SERIAL PRIMARY KEY,
    dept_name   VARCHAR(100) NOT NULL,
    location    VARCHAR(100),
    budget      NUMERIC(12,2),
    created_at  TIMESTAMP DEFAULT NOW()
)
""")

cursor.execute("""
CREATE TABLE jobs (
    job_id      VARCHAR(20) PRIMARY KEY,
    job_title   VARCHAR(100) NOT NULL,
    min_salary  NUMERIC(10,2),
    max_salary  NUMERIC(10,2)
)
""")

cursor.execute("""
CREATE TABLE employees (
    employee_id SERIAL PRIMARY KEY,
    first_name  VARCHAR(50) NOT NULL,
    last_name   VARCHAR(50) NOT NULL,
    email       VARCHAR(100) UNIQUE,
    phone       VARCHAR(20),
    hire_date   DATE DEFAULT CURRENT_DATE,
    job_id      VARCHAR(20) REFERENCES jobs(job_id),
    salary      NUMERIC(10,2),
    dept_id     INTEGER REFERENCES departments(dept_id),
    manager_id  INTEGER,
    status      VARCHAR(20) DEFAULT 'ACTIVE',
    created_at  TIMESTAMP DEFAULT NOW(),
    modified_by VARCHAR(50)
)
""")

cursor.execute("""
CREATE TABLE salary_history (
    history_id    SERIAL PRIMARY KEY,
    employee_id   INTEGER REFERENCES employees(employee_id),
    old_salary    NUMERIC(10,2),
    new_salary    NUMERIC(10,2),
    change_date   TIMESTAMP DEFAULT NOW(),
    change_reason VARCHAR(200),
    changed_by    VARCHAR(50)
)
""")

cursor.execute("""
CREATE TABLE projects (
    project_id   SERIAL PRIMARY KEY,
    project_name VARCHAR(200) NOT NULL,
    description  VARCHAR(500),
    start_date   DATE,
    end_date     DATE,
    budget       NUMERIC(12,2),
    status       VARCHAR(20) DEFAULT 'ACTIVE',
    dept_id      INTEGER REFERENCES departments(dept_id)
)
""")

cursor.execute("""
CREATE TABLE performance_reviews (
    review_id   SERIAL PRIMARY KEY,
    employee_id INTEGER REFERENCES employees(employee_id),
    review_date DATE DEFAULT CURRENT_DATE,
    reviewer_id INTEGER,
    rating      NUMERIC(2,1),
    comments    VARCHAR(1000),
    goals_met   VARCHAR(10)
)
""")

conn.commit()
print("✅ All tables created!")

# ── Insert data ────────────────────────────────────────────────────────────
print("\n📊 Inserting data...")

# Jobs
jobs = [
    ("IT_PROG",  "IT Programmer",           50000, 120000),
    ("IT_MGR",   "IT Manager",              80000, 150000),
    ("DBA",      "Database Administrator",  70000, 140000),
    ("AI_ENG",   "AI Engineer",             90000, 180000),
    ("HR_REP",   "HR Representative",       40000,  80000),
    ("HR_MGR",   "HR Manager",              60000, 120000),
    ("FIN_ANA",  "Financial Analyst",       55000, 110000),
    ("FIN_MGR",  "Finance Manager",         75000, 145000),
    ("MKT_REP",  "Marketing Representative",45000,  90000),
    ("MKT_MGR",  "Marketing Manager",       65000, 130000),
    ("SA_REP",   "Sales Representative",    40000, 100000),
    ("SA_MGR",   "Sales Manager",           70000, 140000),
]
cursor.executemany(
    "INSERT INTO jobs VALUES (%s,%s,%s,%s)", jobs)
print("✅ Jobs inserted!")

# Departments
depts = [
    ("Information Technology", "Edmonton",  150000),
    ("Human Resources",        "Edmonton",   80000),
    ("Finance",                "Toronto",   200000),
    ("Marketing",              "Vancouver", 120000),
    ("Sales",                  "Calgary",   300000),
    ("AI Research",            "Edmonton",  250000),
]
cursor.executemany(
    "INSERT INTO departments (dept_name, location, budget) VALUES (%s,%s,%s)", depts)
print("✅ Departments inserted!")
conn.commit()

# Employees
employees = [
    ("John",    "Doe",      "john.doe@company.com",       "780-111-2222", "2026-01-15", "IT_PROG",  65000, 1),
    ("Jane",    "Smith",    "jane.smith@company.com",     "780-222-3333", "2024-05-20", "AI_ENG",   95000, 6),
    ("Bob",     "Johnson",  "bob.johnson@company.com",    "780-333-4444", "2023-08-10", "DBA",      78000, 1),
    ("Alice",   "Williams", "alice.williams@company.com", "780-444-5555", "2022-03-01", "IT_MGR",  110000, 1),
    ("Charlie", "Brown",    "charlie.brown@company.com",  "780-555-6666", "2021-11-15", "HR_MGR",   85000, 2),
    ("Diana",   "Prince",   "diana.prince@company.com",   "780-666-7777", "2023-06-20", "FIN_ANA",  72000, 3),
    ("Edward",  "Norton",   "edward.norton@company.com",  "780-777-8888", "2022-09-05", "FIN_MGR", 125000, 3),
    ("Fiona",   "Green",    "fiona.green@company.com",    "780-888-9999", "2024-01-10", "MKT_REP",  52000, 4),
    ("George",  "Miller",   "george.miller@company.com",  "780-999-0000", "2020-07-22", "SA_MGR",  135000, 5),
    ("Helen",   "Troy",     "helen.troy@company.com",     "780-101-1010", "2023-12-01", "AI_ENG",   98000, 6),
    ("Ivan",    "Drago",    "ivan.drago@company.com",     "780-202-2020", "2021-04-18", "SA_REP",   58000, 5),
    ("Julia",   "Roberts",  "julia.roberts@company.com",  "780-303-3030", "2022-08-30", "HR_REP",   48000, 2),
]
cursor.executemany("""
    INSERT INTO employees
    (first_name, last_name, email, phone, hire_date, job_id, salary, dept_id)
    VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
""", employees)
print("✅ Employees inserted!")
conn.commit()

# Performance reviews
reviews = [
    (1, "2025-12-31", 2, 4.5, "Excellent AI integration", "YES"),
    (2, "2025-12-31", 4, 4.8, "Outstanding AI skills",    "YES"),
    (3, "2025-12-31", 4, 4.2, "Strong DBA performance",   "YES"),
    (4, "2025-12-31", 9, 4.9, "Exceptional leadership",   "YES"),
    (5, "2025-12-31", 9, 4.0, "Good HR management",       "YES"),
    (6, "2025-12-31", 7, 3.8, "Solid financial analysis",  "YES"),
    (7, "2025-12-31", 9, 4.6, "Great finance leadership",  "YES"),
    (8, "2025-12-31", 9, 3.5, "Needs improvement",        "NO"),
    (9, "2025-12-31", 9, 4.7, "Top sales performer",      "YES"),
    (10,"2025-12-31", 4, 4.9, "Brilliant AI research",    "YES"),
]
cursor.executemany("""
    INSERT INTO performance_reviews
    (employee_id, review_date, reviewer_id, rating, comments, goals_met)
    VALUES (%s,%s,%s,%s,%s,%s)
""", reviews)
print("✅ Performance reviews inserted!")
conn.commit()

cursor.close()
conn.close()

print("\n" + "="*50)
print("🎉 PostgreSQL setup complete!")
print("="*50)
print("  ✅ departments  (6 records)")
print("  ✅ jobs         (12 records)")
print("  ✅ employees    (12 records)")
print("  ✅ performance_reviews (10 records)")