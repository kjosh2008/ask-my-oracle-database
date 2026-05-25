import oracledb
import psycopg2
import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# ── 1. Connections ─────────────────────────────────────────────────────────
def get_oracle():
    return oracledb.connect(
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        dsn=os.getenv("DB_DSN")
    )

def get_postgres():
    return psycopg2.connect(
        host=os.getenv("PG_HOST"),
        port=os.getenv("PG_PORT"),
        database=os.getenv("PG_DB"),
        user=os.getenv("PG_USER"),
        password=os.getenv("PG_PASSWORD")
    )

# ── 2. Get Schema ──────────────────────────────────────────────────────────
def get_oracle_schema():
    conn = get_oracle()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT table_name FROM all_tables
        WHERE owner = UPPER(:1)
        ORDER BY table_name
    """, [os.getenv("DB_USER")])
    tables = [r[0] for r in cursor.fetchall()]
    cursor.close()
    conn.close()
    return tables

def get_postgres_schema():
    conn = get_postgres()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT table_name FROM information_schema.tables
        WHERE table_schema = 'public'
        ORDER BY table_name
    """)
    tables = [r[0] for r in cursor.fetchall()]
    cursor.close()
    conn.close()
    return tables

# ── 3. Run Query ───────────────────────────────────────────────────────────
def run_oracle_query(sql):
    try:
        conn = get_oracle()
        cursor = conn.cursor()
        cursor.execute(sql)
        columns = [d[0] for d in cursor.description]
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        if not rows:
            return "No results found."
        result = " | ".join(columns) + "\n" + "-"*50 + "\n"
        for row in rows:
            result += " | ".join([str(v) if v is not None else "NULL" for v in row]) + "\n"
        return result
    except Exception as e:
        return f"Oracle Error: {str(e)}"

def run_postgres_query(sql):
    try:
        conn = get_postgres()
        cursor = conn.cursor()
        cursor.execute(sql)
        columns = [d[0] for d in cursor.description]
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        if not rows:
            return "No results found."
        result = " | ".join(columns) + "\n" + "-"*50 + "\n"
        for row in rows:
            result += " | ".join([str(v) if v is not None else "NULL" for v in row]) + "\n"
        return result
    except Exception as e:
        return f"PostgreSQL Error: {str(e)}"

# ── 4. AI Router ───────────────────────────────────────────────────────────
def ask_dual_db(question):
    oracle_tables = get_oracle_schema()
    pg_tables = get_postgres_schema()

    prompt = f"""You are an expert database assistant with access to TWO databases:

1. ORACLE 23AI DATABASE:
Tables: {', '.join(oracle_tables)}
IMPORTANT: Oracle uses UPPERCASE column and table names.
Columns: EMPLOYEE_ID, FIRST_NAME, LAST_NAME, EMAIL, SALARY, DEPT_ID, JOB_ID, STATUS, RATING, BUDGET
JOB_ID values: IT_PROG, IT_MGR, DBA, AI_ENG, HR_REP, HR_MGR, FIN_ANA, FIN_MGR, MKT_REP, MKT_MGR, SA_REP, SA_MGR
STATUS values: ACTIVE
Oracle syntax rules:
  - Pagination: FETCH FIRST n ROWS ONLY
  - Null check: NVL(column, 0)
  - Current date: SYSDATE
  - String functions: UPPER(), SUBSTR()
Example Oracle SQL:
  SELECT FIRST_NAME, LAST_NAME, SALARY FROM EMPLOYEES ORDER BY SALARY DESC FETCH FIRST 5 ROWS ONLY
  SELECT E.FIRST_NAME, E.LAST_NAME, PR.RATING FROM EMPLOYEES E JOIN PERFORMANCE_REVIEWS PR ON E.EMPLOYEE_ID = PR.EMPLOYEE_ID ORDER BY PR.RATING DESC FETCH FIRST 5 ROWS ONLY
  SELECT E.FIRST_NAME, E.LAST_NAME, D.DEPT_NAME FROM EMPLOYEES E JOIN DEPARTMENTS D ON E.DEPT_ID = D.DEPT_ID

2. POSTGRESQL 18 DATABASE:
Tables: {', '.join(pg_tables)}
IMPORTANT: PostgreSQL uses lowercase column and table names.
Columns: employee_id, first_name, last_name, email, salary, dept_id, job_id, status, rating, budget
job_id values: IT_PROG, IT_MGR, DBA, AI_ENG, HR_REP, HR_MGR, FIN_ANA, FIN_MGR, MKT_REP, MKT_MGR, SA_REP, SA_MGR
status values: ACTIVE
PostgreSQL syntax rules:
  - Pagination: LIMIT n
  - Null check: COALESCE(column, 0)
  - Current date: NOW()
  - String functions: UPPER(), SUBSTRING()
Example PostgreSQL SQL:
  SELECT first_name, last_name, salary FROM employees ORDER BY salary DESC LIMIT 5
  SELECT e.first_name, e.last_name, pr.rating FROM employees e JOIN performance_reviews pr ON e.employee_id = pr.employee_id ORDER BY pr.rating DESC LIMIT 5
  SELECT e.first_name, e.last_name, d.dept_name FROM employees e JOIN departments d ON e.dept_id = d.dept_id

RULES:
- Always use correct case for the chosen database
- For Oracle: ALL column names and table names MUST be UPPERCASE
- For PostgreSQL: all column names and table names must be lowercase
- Only generate SELECT queries, never INSERT/UPDATE/DELETE

User question: {question}

Respond in this EXACT format with no extra text:
DATABASE: [ORACLE or POSTGRESQL]
SQL: [your complete SQL query on one line]
REASON: [one line explaining why you chose this database]"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=500,
        temperature=0.1
    )

    answer = response.choices[0].message.content.strip()

    # Parse response
    db_choice = ""
    sql = ""
    reason = ""

    for line in answer.split('\n'):
        line = line.strip()
        if line.startswith("DATABASE:"):
            db_choice = line.replace("DATABASE:", "").strip()
        elif line.startswith("SQL:"):
            sql = line.replace("SQL:", "").strip()
        elif line.startswith("REASON:"):
            reason = line.replace("REASON:", "").strip()

    # Run on correct database
    if "ORACLE" in db_choice.upper():
        result = run_oracle_query(sql)
        db_used = "🔴 Oracle 23ai"
    else:
        result = run_postgres_query(sql)
        db_used = "🐘 PostgreSQL 18"

    return db_used, sql, reason, result

# ── 5. Main Loop ───────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("🔮 Dual Database AI Assistant")
    print("="*60)
    print(f"🔴 Oracle tables:     {', '.join(get_oracle_schema())}")
    print(f"🐘 PostgreSQL tables: {', '.join(get_postgres_schema())}")
    print("="*60)
    print("Commands:")
    print("  ask anything     — AI picks the right database")
    print("  oracle: <query>  — Force Oracle")
    print("  pg: <query>      — Force PostgreSQL")
    print("  quit             — Exit")
    print("="*60 + "\n")

    while True:
        try:
            question = input("You: ").strip()
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break

        if not question:
            continue
        if question.lower() == "quit":
            print("Goodbye!")
            break

        # Force Oracle
        elif question.lower().startswith("oracle:"):
            sql = question[7:].strip()
            result = run_oracle_query(sql)
            print(f"\n🔴 Oracle 23ai")
            print(f"📝 SQL: {sql}")
            print(f"📊 Result:\n{result}\n")

        # Force PostgreSQL
        elif question.lower().startswith("pg:"):
            sql = question[3:].strip()
            result = run_postgres_query(sql)
            print(f"\n🐘 PostgreSQL 18")
            print(f"📝 SQL: {sql}")
            print(f"📊 Result:\n{result}\n")

        # AI picks database
        else:
            print("\n⏳ Thinking...\n")
            db_used, sql, reason, result = ask_dual_db(question)
            print(f"🗄️  Database: {db_used}")
            print(f"💡 Reason:   {reason}")
            print(f"📝 SQL:      {sql}")
            print(f"📊 Result:\n{result}\n")