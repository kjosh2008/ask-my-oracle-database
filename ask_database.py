import sqlite3
import pandas as pd
import requests
import json

# ── 1. Create a sample database ────────────────────────────────────────────
def create_sample_db():
    conn = sqlite3.connect("company.db")
    cursor = conn.cursor()

    cursor.executescript("""
        DROP TABLE IF EXISTS employees;
        DROP TABLE IF EXISTS departments;

        CREATE TABLE departments (
            dept_id   INTEGER PRIMARY KEY,
            dept_name TEXT NOT NULL
        );

        CREATE TABLE employees (
            emp_id    INTEGER PRIMARY KEY,
            name      TEXT NOT NULL,
            salary    REAL,
            dept_id   INTEGER,
            hire_date TEXT,
            FOREIGN KEY (dept_id) REFERENCES departments(dept_id)
        );

        INSERT INTO departments VALUES (1,'IT'),(2,'HR'),(3,'Finance');

        INSERT INTO employees VALUES
            (1,'Alice Johnson', 12500, 1, '2022-01-15'),
            (2,'Bob Smith',     9800,  2, '2021-06-01'),
            (3,'Carol White',   15000, 1, '2020-03-10'),
            (4,'David Lee',     11200, 3, '2023-02-20'),
            (5,'Eva Brown',     13400, 1, '2021-11-05');
    """)

    conn.commit()
    conn.close()
    print("✅ Sample database created!")


# ── 2. Get schema ──────────────────────────────────────────────────────────
def get_schema():
    conn = sqlite3.connect("company.db")
    cursor = conn.cursor()

    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()

    schema = ""
    for (table,) in tables:
        cursor.execute(f"PRAGMA table_info({table});")
        columns = cursor.fetchall()
        cols = ", ".join([f"{col[1]} ({col[2]})" for col in columns])
        schema += f"Table: {table}\nColumns: {cols}\n\n"

    conn.close()
    return schema


# ── 3. Run SQL query ───────────────────────────────────────────────────────
def run_query(sql):
    try:
        conn = sqlite3.connect("company.db")
        df = pd.read_sql_query(sql, conn)
        conn.close()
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


# ── 5. Main function ───────────────────────────────────────────────────────
def ask_database(question):
    global conversation_history
    schema = get_schema()

    # Build conversation context
    history_text = ""
    if conversation_history:
        history_text = "Previous conversation:\n"
        for msg in conversation_history[-6:]:  # last 6 messages
            history_text += f"{msg['role'].upper()}: {msg['content']}\n"
        history_text += "\n"

    sql_prompt = f"""You are an expert Oracle SQL assistant.
Here is the Oracle database schema:
{schema}

{history_text}Now answer this new question: {question}

Rules:
- Use Oracle SQL syntax only
- No LIMIT keyword, use ROWNUM or FETCH FIRST N ROWS ONLY instead
- Return ONLY the raw SQL query
- No explanation, no markdown, no backticks"""

    sql_query = ask_ollama(sql_prompt)
    sql_query = sql_query.replace("```sql", "").replace("```", "").strip()
    result = run_query(sql_query)

    explain_prompt = f"""You are a helpful data assistant.
{history_text}
The user asked: "{question}"
The SQL query returned:
{result}
Explain this in 1-2 simple sentences, considering the conversation context."""

    answer = ask_ollama(explain_prompt)

    # Save to memory
    conversation_history.append({"role": "user", "content": question})
    conversation_history.append({"role": "assistant", "content": answer})

    return {"sql": sql_query, "result": result, "answer": answer}


# ── 6. Main loop ───────────────────────────────────────────────────────────
if __name__ == "__main__":
    create_sample_db()
    print("\n🤖 Ask Your Database (type 'quit' to exit)\n")

    while True:
        question = input("Your question: ").strip()
        if question.lower() == "quit":
            break
        if question:
            ask_database(question)

@app.route("/clear", methods=["POST"])
def clear():
    global conversation_history
    conversation_history = []
    return jsonify({"status": "cleared"})