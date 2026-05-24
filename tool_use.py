from groq import Groq
import os
import json
import oracledb
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# ── 1. Define your tools (functions AI can call) ───────────────────────────
def get_connection():
    return oracledb.connect(
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        dsn=os.getenv("DB_DSN")
    )

def get_highest_salary():
    """Get employee with highest salary"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT FIRST_NAME, LAST_NAME, SALARY 
        FROM EMPLOYEES 
        WHERE SALARY = (SELECT MAX(SALARY) FROM EMPLOYEES)
    """)
    row = cursor.fetchone()
    conn.close()
    if row:
        return {"first_name": row[0], "last_name": row[1], "salary": row[2]}
    return {"error": "No data found"}

def get_recent_hires(limit=3):
    """Get most recently hired employees"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(f"""
        SELECT FIRST_NAME, LAST_NAME, HIRE_DATE 
        FROM EMPLOYEES 
        ORDER BY HIRE_DATE DESC
        FETCH FIRST {limit} ROWS ONLY
    """)
    rows = cursor.fetchall()
    conn.close()
    return [{"first_name": r[0], "last_name": r[1], "hire_date": str(r[2])} for r in rows]

def get_salary_stats():
    """Get salary statistics"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT 
            COUNT(*) as total_employees,
            AVG(SALARY) as avg_salary,
            MAX(SALARY) as max_salary,
            MIN(SALARY) as min_salary
        FROM EMPLOYEES
        WHERE SALARY IS NOT NULL
    """)
    row = cursor.fetchone()
    conn.close()
    return {
        "total_employees": row[0],
        "avg_salary": round(float(row[1]), 2),
        "max_salary": float(row[2]),
        "min_salary": float(row[3])
    }

def get_audit_log():
    """Get recent salary changes from audit table"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT EMPLOYEE_ID, ACTION, OLD_SALARY, NEW_SALARY, CHANGED_DATE
        FROM EMPLOYEE_AUDIT
        ORDER BY CHANGED_DATE DESC
        FETCH FIRST 5 ROWS ONLY
    """)
    rows = cursor.fetchall()
    conn.close()
    return [
        {
            "employee_id": r[0],
            "action": r[1],
            "old_salary": float(r[2]) if r[2] else None,
            "new_salary": float(r[3]) if r[3] else None,
            "changed_date": str(r[4])
        } for r in rows
    ]


# ── 2. Tool registry ───────────────────────────────────────────────────────
TOOLS = {
    "get_highest_salary": get_highest_salary,
    "get_recent_hires": get_recent_hires,
    "get_salary_stats": get_salary_stats,
    "get_audit_log": get_audit_log
}

TOOL_DESCRIPTIONS = """
Available tools:
- get_highest_salary: Use when user asks who has highest/maximum salary
- get_recent_hires: Use when user asks about recently hired employees
- get_salary_stats: Use when user asks about average, min, max, or general salary statistics
- get_audit_log: Use when user asks about salary changes, audit history, or modifications
"""


# ── 3. AI Router — decides which tool to call ─────────────────────────────
def route_question(question):
    prompt = f"""{TOOL_DESCRIPTIONS}

User question: "{question}"

Which tool should be called to answer this question?
Return ONLY a JSON object, no markdown, no backticks:
{{
  "tool": "tool_name_here",
  "reason": "why this tool fits"
}}"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=100
    )
    result = response.choices[0].message.content.strip()
    return json.loads(result)


# ── 4. Answer generator ────────────────────────────────────────────────────
def generate_answer(question, tool_result):
    prompt = f"""The user asked: "{question}"
The database returned this data: {json.dumps(tool_result)}
Answer the user's question in 1-2 friendly sentences using this data."""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=150
    )
    return response.choices[0].message.content.strip()


# ── 5. Main function ───────────────────────────────────────────────────────
def smart_answer(question):
    print(f"\n{'='*50}")
    print(f"❓ Question: {question}")
    print(f"{'='*50}")

    # Step 1: AI picks the right tool
    routing = route_question(question)
    tool_name = routing["tool"]
    print(f"🔧 AI chose tool: {tool_name}")
    print(f"💭 Reason: {routing['reason']}")

    # Step 2: Call the actual function
    tool_fn = TOOLS.get(tool_name)
    if not tool_fn:
        print("❌ Unknown tool selected")
        return

    data = tool_fn()
    print(f"📊 Data: {json.dumps(data, indent=2)}")

    # Step 3: AI explains the result
    answer = generate_answer(question, data)
    print(f"💬 Answer: {answer}")


# ── 6. Test with different questions ──────────────────────────────────────
if __name__ == "__main__":
    questions = [
        "Who earns the most money?",
        "Who joined the company most recently?",
        "What is the average salary?",
        "Show me all salary changes"
    ]

    for q in questions:
        smart_answer(q)