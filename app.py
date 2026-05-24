from flask import Flask, request, jsonify, render_template_string
from dotenv import load_dotenv
from groq import Groq
import oracledb
import pandas as pd
import requests
import os

load_dotenv()

app = Flask(__name__)

# ── 1. Oracle Connection ───────────────────────────────────────────────────
DB_USER     = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_DSN      = os.getenv("DB_DSN")

groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

conversation_history = []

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
from groq import Groq
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def ask_ollama(prompt):
    response = groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=1000
    )
    return response.choices[0].message.content.strip()

# ── 5. Ask Database with Memory ────────────────────────────────────────────
def ask_database(question):
    global conversation_history
    schema = get_schema()

    history_text = ""
    if conversation_history:
        history_text = "Previous conversation:\n"
        for msg in conversation_history[-6:]:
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

    conversation_history.append({"role": "user", "content": question})
    conversation_history.append({"role": "assistant", "content": answer})

    return {"sql": sql_query, "result": result, "answer": answer}


# ── 6. HTML Page ───────────────────────────────────────────────────────────
HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Ask My Oracle Database</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body { font-family: -apple-system, sans-serif; background: #1a1a2e; color: #eee; height: 100vh; display: flex; flex-direction: column; }
        header { background: #16213e; padding: 16px 24px; border-bottom: 1px solid #0f3460; display: flex; justify-content: space-between; align-items: center; }
        header h1 { font-size: 20px; color: #e94560; }
        header p { font-size: 13px; color: #888; margin-top: 4px; }
        .clear-btn { background: #333; color: #aaa; border: none; padding: 6px 14px; border-radius: 6px; font-size: 12px; cursor: pointer; }
        .clear-btn:hover { background: #555; }
        #chat { flex: 1; overflow-y: auto; padding: 24px; display: flex; flex-direction: column; gap: 16px; }
        .message { max-width: 80%; padding: 12px 16px; border-radius: 12px; line-height: 1.6; }
        .user { background: #0f3460; align-self: flex-end; border-bottom-right-radius: 4px; }
        .bot { background: #16213e; align-self: flex-start; border-bottom-left-radius: 4px; border: 1px solid #0f3460; }
        .bot .answer { font-size: 15px; margin-bottom: 10px; color: #eee; }
        .bot .sql-block { background: #0a0a1a; padding: 10px; border-radius: 8px; font-family: monospace; font-size: 12px; color: #4ecca3; margin-bottom: 8px; white-space: pre-wrap; }
        .bot .result-block { background: #0a0a1a; padding: 10px; border-radius: 8px; font-family: monospace; font-size: 12px; color: #f5a623; white-space: pre-wrap; }
        .label { font-size: 11px; color: #888; margin-bottom: 4px; text-transform: uppercase; letter-spacing: 1px; }
        .thinking { color: #888; font-style: italic; font-size: 14px; }
        #input-area { background: #16213e; padding: 16px 24px; border-top: 1px solid #0f3460; display: flex; gap: 12px; }
        #question { flex: 1; background: #0f3460; border: 1px solid #e94560; border-radius: 8px; padding: 12px 16px; color: #eee; font-size: 15px; outline: none; }
        #question::placeholder { color: #666; }
        button#send-btn { background: #e94560; color: white; border: none; padding: 12px 24px; border-radius: 8px; font-size: 15px; cursor: pointer; }
        button#send-btn:hover { background: #c73652; }
        button#send-btn:disabled { background: #555; cursor: not-allowed; }
    </style>
</head>
<body>
    <header>
        <div>
            <h1>🔮 Ask My Oracle Database</h1>
            <p>Powered by Oracle 23ai + Gemma4 (Ollama)</p>
        </div>
        <button class="clear-btn" onclick="clearChat()">🗑 Clear Chat</button>
    </header>

    <div id="chat">
        <div class="message bot">
            <div class="answer">👋 Hello! I'm connected to your Oracle 23ai database and I remember our conversation. Ask me anything!</div>
        </div>
    </div>

    <div id="input-area">
        <input type="text" id="question" placeholder="e.g. Who has the highest salary?" />
        <button id="send-btn" onclick="ask()">Ask</button>
    </div>

    <script>
        const chat = document.getElementById('chat');
        const input = document.getElementById('question');
        const btn = document.getElementById('send-btn');

        input.addEventListener('keydown', e => { if (e.key === 'Enter') ask(); });

        function addMessage(html, type) {
            const div = document.createElement('div');
            div.className = `message ${type}`;
            div.innerHTML = html;
            chat.appendChild(div);
            chat.scrollTop = chat.scrollHeight;
            return div;
        }

        async function ask() {
            const q = input.value.trim();
            if (!q) return;

            addMessage(q, 'user');
            input.value = '';
            btn.disabled = true;

            const thinking = addMessage('<span class="thinking">⏳ Thinking...</span>', 'bot');

            try {
                const res = await fetch('/ask', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ question: q })
                });
                const data = await res.json();

                thinking.innerHTML = `
                    <div class="answer">💬 ${data.answer}</div>
                    <div class="label">Generated SQL</div>
                    <div class="sql-block">${data.sql}</div>
                    <div class="label">Query Result</div>
                    <div class="result-block">${data.result}</div>
                `;
            } catch (err) {
                thinking.innerHTML = '<span style="color:red">❌ Error connecting to server.</span>';
            }

            btn.disabled = false;
            input.focus();
        }

        async function clearChat() {
            await fetch('/clear', { method: 'POST' });
            chat.innerHTML = '<div class="message bot"><div class="answer">🧹 Chat cleared! Ask me a new question.</div></div>';
        }
    </script>
</body>
</html>
"""

# ── 7. Routes ──────────────────────────────────────────────────────────────
@app.route("/")
def index():
    return render_template_string(HTML)

@app.route("/ask", methods=["POST"])
def ask():
    data = request.get_json()
    question = data.get("question", "")
    result = ask_database(question)
    return jsonify(result)

@app.route("/clear", methods=["POST"])
def clear():
    global conversation_history
    conversation_history = []
    return jsonify({"status": "cleared"})


# ── 8. Start Server ────────────────────────────────────────────────────────
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port, debug=False)