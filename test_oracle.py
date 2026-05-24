import oracledb
import pandas as pd
import requests

# ── 1. Oracle Connection ───────────────────────────────────────────────────
DB_USER     = "appuser"
DB_PASSWORD = "Welcome1"
DB_DSN      = "localhost:1521/pdb26"

def get_connection():
    return oracledb.connect(user=DB_USER, password=DB_PASSWORD, dsn=DB_DSN)


# ── 2. Get Schema ──────────────────────────────────────────────────────────
def get_schema():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT table_name 
        FROM all_tables 
        WHERE owner = UPPER(:1)
        ORDER BY table_name
    """, [DB_USER])

    tables = cursor.fetchall()

    if not tables:
        print("⚠️  No tables found for this user.")
        return "No tables found."

    schema = ""
    for (table,) in tables:
        cursor.execute("""
            SELECT column_name, data_type
            FROM all_tab_columns
            WHERE owner = UPPER(:1)
            AND table_name = :2
            ORDER BY column_id
        """, [DB_USER, table])

        columns = cursor.fetchall()
        cols = ", ".join([f"{col[0]} ({col[1]})" for col in columns])
        schema += f"Table: {table}\nColumns: {cols}\n\n"

    cursor.close()
    conn.close()
    return schema


# ── 3. Run SQL Query ───────────────────────────────────────────────────────
def run_query(sql):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(sql)
        columns = [desc[0] for desc in cursor.description]
        rows = cursor.fetchall()
        cursor.close()
        conn.close()

        if not rows:
            return "No results found."

        df = pd.DataFrame(rows, columns=columns)
        return df.to_string(index=False)
    except Exception as e:
        return f"SQL Error: {e}"


# ── 4. Ask Ollama ──────────────────────────────────────────────────────────
def ask_ollama(prompt):
    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "gemma4",
            "prompt": prompt,
            "stream": False
        }
    )
    return response.json()["response"].strip()


# ── 5. Main Function ───────────────────────────────────────────────────────
def ask_database(question, schema):

    # Step A: Generate Oracle SQL
    sql_prompt = f"""You are an expert Oracle SQL assistant.
Here is the Oracle database schema:
{schema}

Write an Oracle SQL query to answer this question: {question}

Rules:
- Use Oracle SQL syntax only
- No LIMIT keyword, use ROWNUM or FETCH FIRST N ROWS ONLY instead
- Return ONLY the raw SQL query
- No explanation, no markdown, no backticks"""

    print("\n⏳ Generating SQL...")
    sql_query = ask_ollama(sql_prompt)
    sql_query = sql_query.replace("```sql", "").replace("```", "").strip()
    print(f"\n📝 Generated SQL:\n{sql_query}")

    # Step B: Run the SQL
    result = run_query(sql_query)
    print(f"\n📊 Query Result:\n{result}")

    # Step C: Explain in plain English
    explain_prompt = f"""The user asked: "{question}"
The SQL query returned:
{result}
Explain this in 1-2 simple sentences."""

    print("\n⏳ Generating answer...")
    answer = ask_ollama(explain_prompt)
    print(f"\n💬 Answer:\n{answer}\n")


# ── 6. Main Loop ───────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("🔌 Connecting to Oracle 23ai on GCP...")
    try:
        conn = get_connection()
        print(f"✅ Connected! Oracle version: {conn.version}")
        conn.close()
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        exit()

    print("\n📋 Loading schema...")
    schema = get_schema()
    print(f"✅ Schema loaded!\n{schema}")

    print("\n🤖 Ask Your Oracle Database (type 'quit' to exit)\n")

    while True:
        question = input("Your question: ").strip()
        if question.lower() == "quit":
            break
        if question:
            ask_database(question, schema)