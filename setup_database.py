import oracledb
import os
from dotenv import load_dotenv

load_dotenv()

conn = oracledb.connect(
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    dsn=os.getenv("DB_DSN")
)
cursor = conn.cursor()

print("🔌 Connected to Oracle 23ai!\n")

# ── Helper function ────────────────────────────────────────────────────────
def execute(sql, description=""):
    try:
        cursor.execute(sql)
        if description:
            print(f"✅ {description}")
    except Exception as e:
        if "ORA-00942" in str(e) or "ORA-04043" in str(e):
            pass  # Table doesn't exist - that's fine
        else:
            print(f"⚠️  {description}: {e}")

# ── Drop existing tables ───────────────────────────────────────────────────
print("🗑️  Dropping existing tables...")
execute("DROP TABLE EMPLOYEE_PROJECTS CASCADE CONSTRAINTS", "Drop EMPLOYEE_PROJECTS")
execute("DROP TABLE PERFORMANCE_REVIEWS CASCADE CONSTRAINTS", "Drop PERFORMANCE_REVIEWS")
execute("DROP TABLE SALARY_HISTORY CASCADE CONSTRAINTS", "Drop SALARY_HISTORY")
execute("DROP TABLE EMPLOYEE_AUDIT CASCADE CONSTRAINTS", "Drop EMPLOYEE_AUDIT")
execute("DROP TABLE EMPLOYEES CASCADE CONSTRAINTS", "Drop EMPLOYEES")
execute("DROP TABLE PROJECTS CASCADE CONSTRAINTS", "Drop PROJECTS")
execute("DROP TABLE DEPARTMENTS CASCADE CONSTRAINTS", "Drop DEPARTMENTS")
execute("DROP TABLE JOBS CASCADE CONSTRAINTS", "Drop JOBS")

# ── Create DEPARTMENTS ─────────────────────────────────────────────────────
print("\n📋 Creating tables...")
execute("""
CREATE TABLE DEPARTMENTS (
    DEPT_ID      NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    DEPT_NAME    VARCHAR2(100) NOT NULL,
    LOCATION     VARCHAR2(100),
    MANAGER_ID   NUMBER,
    BUDGET       NUMBER(12,2),
    CREATED_DATE DATE DEFAULT SYSDATE
)
""", "Create DEPARTMENTS")

# ── Create JOBS ────────────────────────────────────────────────────────────
execute("""
CREATE TABLE JOBS (
    JOB_ID       VARCHAR2(20) PRIMARY KEY,
    JOB_TITLE    VARCHAR2(100) NOT NULL,
    MIN_SALARY   NUMBER(10,2),
    MAX_SALARY   NUMBER(10,2)
)
""", "Create JOBS")

# ── Create EMPLOYEES ───────────────────────────────────────────────────────
execute("""
CREATE TABLE EMPLOYEES (
    EMPLOYEE_ID   NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    FIRST_NAME    VARCHAR2(50) NOT NULL,
    LAST_NAME     VARCHAR2(50) NOT NULL,
    EMAIL         VARCHAR2(100) UNIQUE,
    PHONE         VARCHAR2(20),
    HIRE_DATE     DATE DEFAULT SYSDATE,
    JOB_ID        VARCHAR2(20) REFERENCES JOBS(JOB_ID),
    SALARY        NUMBER(10,2),
    DEPT_ID       NUMBER REFERENCES DEPARTMENTS(DEPT_ID),
    MANAGER_ID    NUMBER,
    STATUS        VARCHAR2(20) DEFAULT 'ACTIVE',
    CREATED_DATE  DATE DEFAULT SYSDATE,
    MODIFIED_BY   VARCHAR2(50)
)
""", "Create EMPLOYEES")

# ── Create SALARY_HISTORY ──────────────────────────────────────────────────
execute("""
CREATE TABLE SALARY_HISTORY (
    HISTORY_ID    NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    EMPLOYEE_ID   NUMBER REFERENCES EMPLOYEES(EMPLOYEE_ID),
    OLD_SALARY    NUMBER(10,2),
    NEW_SALARY    NUMBER(10,2),
    CHANGE_DATE   DATE DEFAULT SYSDATE,
    CHANGE_REASON VARCHAR2(200),
    CHANGED_BY    VARCHAR2(50)
)
""", "Create SALARY_HISTORY")

# ── Create EMPLOYEE_AUDIT ──────────────────────────────────────────────────
execute("""
CREATE TABLE EMPLOYEE_AUDIT (
    AUDIT_ID      NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    EMPLOYEE_ID   NUMBER,
    ACTION        VARCHAR2(20),
    OLD_SALARY    NUMBER(10,2),
    NEW_SALARY    NUMBER(10,2),
    CHANGED_BY    VARCHAR2(50),
    CHANGED_DATE  DATE DEFAULT SYSDATE
)
""", "Create EMPLOYEE_AUDIT")

# ── Create PROJECTS ────────────────────────────────────────────────────────
execute("""
CREATE TABLE PROJECTS (
    PROJECT_ID    NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    PROJECT_NAME  VARCHAR2(200) NOT NULL,
    DESCRIPTION   VARCHAR2(500),
    START_DATE    DATE,
    END_DATE      DATE,
    BUDGET        NUMBER(12,2),
    STATUS        VARCHAR2(20) DEFAULT 'ACTIVE',
    DEPT_ID       NUMBER REFERENCES DEPARTMENTS(DEPT_ID)
)
""", "Create PROJECTS")

# ── Create EMPLOYEE_PROJECTS ───────────────────────────────────────────────
execute("""
CREATE TABLE EMPLOYEE_PROJECTS (
    EMP_PROJECT_ID NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    EMPLOYEE_ID    NUMBER REFERENCES EMPLOYEES(EMPLOYEE_ID),
    PROJECT_ID     NUMBER REFERENCES PROJECTS(PROJECT_ID),
    ROLE           VARCHAR2(100),
    START_DATE     DATE DEFAULT SYSDATE,
    END_DATE       DATE,
    HOURS_ALLOCATED NUMBER
)
""", "Create EMPLOYEE_PROJECTS")

# ── Create PERFORMANCE_REVIEWS ─────────────────────────────────────────────
execute("""
CREATE TABLE PERFORMANCE_REVIEWS (
    REVIEW_ID     NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    EMPLOYEE_ID   NUMBER REFERENCES EMPLOYEES(EMPLOYEE_ID),
    REVIEW_DATE   DATE DEFAULT SYSDATE,
    REVIEWER_ID   NUMBER,
    RATING        NUMBER(2,1),
    COMMENTS      VARCHAR2(1000),
    GOALS_MET     VARCHAR2(10)
)
""", "Create PERFORMANCE_REVIEWS")

conn.commit()
print("\n✅ All tables created!")

# ── Insert JOBS ────────────────────────────────────────────────────────────
print("\n📊 Inserting data...")

jobs = [
    ("IT_PROG",    "IT Programmer",           50000,  120000),
    ("IT_MGR",     "IT Manager",              80000,  150000),
    ("DBA",        "Database Administrator",  70000,  140000),
    ("AI_ENG",     "AI Engineer",             90000,  180000),
    ("HR_REP",     "HR Representative",       40000,   80000),
    ("HR_MGR",     "HR Manager",              60000,  120000),
    ("FIN_ANA",    "Financial Analyst",       55000,  110000),
    ("FIN_MGR",    "Finance Manager",         75000,  145000),
    ("MKT_REP",    "Marketing Representative",45000,   90000),
    ("MKT_MGR",    "Marketing Manager",       65000,  130000),
    ("SA_REP",     "Sales Representative",    40000,  100000),
    ("SA_MGR",     "Sales Manager",           70000,  140000),
]

for job in jobs:
    execute(f"""
        INSERT INTO JOBS VALUES ('{job[0]}', '{job[1]}', {job[2]}, {job[3]})
    """)
print("✅ Jobs inserted!")

# ── Insert DEPARTMENTS ─────────────────────────────────────────────────────
depts = [
    ("Information Technology", "Edmonton",  150000),
    ("Human Resources",        "Edmonton",   80000),
    ("Finance",                "Toronto",   200000),
    ("Marketing",              "Vancouver", 120000),
    ("Sales",                  "Calgary",   300000),
    ("AI Research",            "Edmonton",  250000),
]

for dept in depts:
    execute(f"""
        INSERT INTO DEPARTMENTS (DEPT_NAME, LOCATION, BUDGET)
        VALUES ('{dept[0]}', '{dept[1]}', {dept[2]})
    """)
print("✅ Departments inserted!")
conn.commit()

# ── Insert EMPLOYEES ───────────────────────────────────────────────────────
employees = [
    ("John",    "Doe",      "john.doe@company.com",      "780-111-2222", "2026-01-15", "IT_PROG",  65000,  1, "ACTIVE"),
    ("Jane",    "Smith",    "jane.smith@company.com",    "780-222-3333", "2024-05-20", "AI_ENG",   95000,  6, "ACTIVE"),
    ("Bob",     "Johnson",  "bob.johnson@company.com",   "780-333-4444", "2023-08-10", "DBA",      78000,  1, "ACTIVE"),
    ("Alice",   "Williams", "alice.williams@company.com","780-444-5555", "2022-03-01", "IT_MGR",  110000,  1, "ACTIVE"),
    ("Charlie", "Brown",    "charlie.brown@company.com", "780-555-6666", "2021-11-15", "HR_MGR",   85000,  2, "ACTIVE"),
    ("Diana",   "Prince",   "diana.prince@company.com",  "780-666-7777", "2023-06-20", "FIN_ANA",  72000,  3, "ACTIVE"),
    ("Edward",  "Norton",   "edward.norton@company.com", "780-777-8888", "2022-09-05", "FIN_MGR", 125000,  3, "ACTIVE"),
    ("Fiona",   "Green",    "fiona.green@company.com",   "780-888-9999", "2024-01-10", "MKT_REP",  52000,  4, "ACTIVE"),
    ("George",  "Miller",   "george.miller@company.com", "780-999-0000", "2020-07-22", "SA_MGR",  135000,  5, "ACTIVE"),
    ("Helen",   "Troy",     "helen.troy@company.com",    "780-101-1010", "2023-12-01", "AI_ENG",   98000,  6, "ACTIVE"),
    ("Ivan",    "Drago",    "ivan.drago@company.com",    "780-202-2020", "2021-04-18", "SA_REP",   58000,  5, "ACTIVE"),
    ("Julia",   "Roberts",  "julia.roberts@company.com", "780-303-3030", "2022-08-30", "HR_REP",   48000,  2, "ACTIVE"),
]

for emp in employees:
    execute(f"""
        INSERT INTO EMPLOYEES 
        (FIRST_NAME, LAST_NAME, EMAIL, PHONE, HIRE_DATE, JOB_ID, SALARY, DEPT_ID, STATUS)
        VALUES ('{emp[0]}', '{emp[1]}', '{emp[2]}', '{emp[3]}',
                TO_DATE('{emp[4]}', 'YYYY-MM-DD'), '{emp[5]}', {emp[6]}, {emp[7]}, '{emp[8]}')
    """)
print("✅ Employees inserted!")
conn.commit()

# ── Insert PROJECTS ────────────────────────────────────────────────────────
projects = [
    ("Oracle AI Migration",    "Migrate legacy systems to Oracle 23ai",    "2025-01-01", "2026-06-30", 500000, "ACTIVE",   1),
    ("HR Digital Transform",   "Digitize HR processes and workflows",       "2025-03-01", "2025-12-31", 150000, "COMPLETED",2),
    ("Sales Analytics Dashboard","Build real-time sales analytics",         "2025-06-01", "2026-03-31", 200000, "ACTIVE",   5),
    ("AI Chatbot Development", "Build AI chatbot for customer service",     "2026-01-01", "2026-12-31", 350000, "ACTIVE",   6),
    ("Finance Automation",     "Automate financial reporting",              "2025-09-01", "2026-06-30", 180000, "ACTIVE",   3),
]

for proj in projects:
    execute(f"""
        INSERT INTO PROJECTS 
        (PROJECT_NAME, DESCRIPTION, START_DATE, END_DATE, BUDGET, STATUS, DEPT_ID)
        VALUES ('{proj[0]}', '{proj[1]}',
                TO_DATE('{proj[2]}', 'YYYY-MM-DD'),
                TO_DATE('{proj[3]}', 'YYYY-MM-DD'),
                {proj[4]}, '{proj[5]}', {proj[6]})
    """)
print("✅ Projects inserted!")
conn.commit()

# ── Insert PERFORMANCE_REVIEWS ─────────────────────────────────────────────
reviews = [
    (1, "2025-12-31", 2, 4.5, "Excellent work on AI integration", "YES"),
    (2, "2025-12-31", 4, 4.8, "Outstanding AI engineering skills", "YES"),
    (3, "2025-12-31", 4, 4.2, "Strong DBA performance",           "YES"),
    (4, "2025-12-31", 9, 4.9, "Exceptional leadership",           "YES"),
    (5, "2025-12-31", 9, 4.0, "Good HR management",               "YES"),
    (6, "2025-12-31", 7, 3.8, "Solid financial analysis",         "YES"),
    (7, "2025-12-31", 9, 4.6, "Great finance leadership",         "YES"),
    (8, "2025-12-31", 9, 3.5, "Needs improvement in targets",     "NO"),
    (9, "2025-12-31", 9, 4.7, "Top sales performer",              "YES"),
    (10,"2025-12-31", 4, 4.9, "Brilliant AI research",            "YES"),
]

for rev in reviews:
    execute(f"""
        INSERT INTO PERFORMANCE_REVIEWS
        (EMPLOYEE_ID, REVIEW_DATE, REVIEWER_ID, RATING, COMMENTS, GOALS_MET)
        VALUES ({rev[0]}, TO_DATE('{rev[1]}', 'YYYY-MM-DD'),
                {rev[2]}, {rev[3]}, '{rev[4]}', '{rev[5]}')
    """)
print("✅ Performance reviews inserted!")

# ── Insert SALARY_HISTORY ──────────────────────────────────────────────────
salary_history = [
    (1,  55000, 65000,  "2026-01-15", "Annual raise",        "HR"),
    (2,  85000, 95000,  "2025-01-01", "Promotion to AI Eng", "HR"),
    (3,  70000, 78000,  "2024-01-01", "Annual raise",        "HR"),
    (4,  95000, 110000, "2023-01-01", "Promotion to Manager","HR"),
    (5,  75000, 85000,  "2024-06-01", "Merit increase",      "HR"),
    (6,  65000, 72000,  "2025-01-01", "Annual raise",        "HR"),
    (7, 115000, 125000, "2024-01-01", "Performance bonus",   "HR"),
    (9, 120000, 135000, "2023-01-01", "Top performer raise",  "HR"),
    (10, 88000, 98000,  "2025-06-01", "AI skills premium",   "HR"),
]

for sal in salary_history:
    execute(f"""
        INSERT INTO SALARY_HISTORY
        (EMPLOYEE_ID, OLD_SALARY, NEW_SALARY, CHANGE_DATE, CHANGE_REASON, CHANGED_BY)
        VALUES ({sal[0]}, {sal[1]}, {sal[2]},
                TO_DATE('{sal[3]}', 'YYYY-MM-DD'), '{sal[4]}', '{sal[5]}')
    """)
print("✅ Salary history inserted!")

conn.commit()
cursor.close()
conn.close()

print("\n" + "="*50)
print("🎉 Database setup complete!")
print("="*50)
print("\nTables created:")
print("  ✅ DEPARTMENTS  (6 records)")
print("  ✅ JOBS         (12 records)")
print("  ✅ EMPLOYEES    (12 records)")
print("  ✅ PROJECTS     (5 records)")
print("  ✅ PERFORMANCE_REVIEWS (10 records)")
print("  ✅ SALARY_HISTORY      (9 records)")
print("  ✅ EMPLOYEE_AUDIT      (empty - ready for triggers)")
print("  ✅ EMPLOYEE_PROJECTS   (empty - ready for data)")