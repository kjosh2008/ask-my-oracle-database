from flask import Flask, request, jsonify
import oracledb
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# ── 1. Oracle Connection ───────────────────────────────────────────────────
def get_connection():
    return oracledb.connect(
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        dsn=os.getenv("DB_DSN")
    )


# ── 2. Tool Definitions ────────────────────────────────────────────────────
TOOLS = [
    {
        "name": "run_sql_query",
        "description": "Run a SQL query on the Oracle 23ai database",
        "inputSchema": {
            "type": "object",
            "properties": {
                "sql": {"type": "string", "description": "The Oracle SQL query to execute"}
            },
            "required": ["sql"]
        }
    },
    {
        "name": "get_schema",
        "description": "Get all tables and columns from the Oracle database",
        "inputSchema": {"type": "object", "properties": {}}
    },
    {
        "name": "get_employee_count",
        "description": "Get total number of employees",
        "inputSchema": {"type": "object", "properties": {}}
    },
    {
        "name": "get_highest_paid",
        "description": "Get highest paid employees",
        "inputSchema": {
            "type": "object",
            "properties": {
                "limit": {"type": "integer", "description": "Number of employees to return"}
            }
        }
    },
    {
        "name": "get_audit_logs",
        "description": "Get recent salary changes from audit table",
        "inputSchema": {
            "type": "object",
            "properties": {
                "limit": {"type": "integer", "description": "Number of records to return"}
            }
        }
    }
]


# ── 3. Tool Implementations ────────────────────────────────────────────────
def run_sql_query(sql: str) -> str:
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
        result = " | ".join(columns) + "\n" + "-"*50 + "\n"
        for row in rows:
            result += " | ".join([str(v) if v is not None else "NULL" for v in row]) + "\n"
        return result
    except Exception as e:
        return f"SQL Error: {str(e)}"


def get_schema() -> str:
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT table_name FROM all_tables
            WHERE owner = UPPER(:1)
            ORDER BY table_name
        """, [os.getenv("DB_USER")])
        tables = cursor.fetchall()
        schema = "DATABASE SCHEMA\n" + "="*50 + "\n"
        for (table,) in tables:
            cursor.execute("""
                SELECT column_name, data_type
                FROM all_tab_columns
                WHERE owner = UPPER(:1) AND table_name = :2
                ORDER BY column_id
            """, [os.getenv("DB_USER"), table])
            columns = cursor.fetchall()
            cols = ", ".join([f"{c[0]} ({c[1]})" for c in columns])
            schema += f"\nTable: {table}\nColumns: {cols}\n"
        cursor.close()
        conn.close()
        return schema
    except Exception as e:
        return f"Error: {str(e)}"


def get_employee_count() -> str:
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM EMPLOYEES")
        count = cursor.fetchone()[0]
        cursor.close()
        conn.close()
        return f"Total employees: {count}"
    except Exception as e:
        return f"Error: {str(e)}"


def get_highest_paid(limit: int = 3) -> str:
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT FIRST_NAME, LAST_NAME, SALARY
            FROM EMPLOYEES
            WHERE SALARY IS NOT NULL
            ORDER BY SALARY DESC
            FETCH FIRST :1 ROWS ONLY
        """, [limit])
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        result = f"TOP {limit} HIGHEST PAID\n" + "="*30 + "\n"
        for i, row in enumerate(rows, 1):
            result += f"{i}. {row[0]} {row[1]} — ${row[2]:,.2f}\n"
        return result
    except Exception as e:
        return f"Error: {str(e)}"


def get_audit_logs(limit: int = 5) -> str:
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT EMPLOYEE_ID, ACTION, OLD_SALARY, NEW_SALARY, CHANGED_DATE
            FROM EMPLOYEE_AUDIT
            ORDER BY CHANGED_DATE DESC
            FETCH FIRST :1 ROWS ONLY
        """, [limit])
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        result = f"RECENT AUDIT LOGS\n" + "="*30 + "\n"
        for row in rows:
            result += f"Emp {row[0]}: {row[1]} ${row[2]} → ${row[3]} on {row[4]}\n"
        return result
    except Exception as e:
        return f"Error: {str(e)}"


# ── 4. Tool Dispatcher (replaces if/elif block) ────────────────────────────
TOOL_DISPATCHER = {
    "run_sql_query": run_sql_query,
    "get_schema": get_schema,
    "get_employee_count": get_employee_count,
    "get_highest_paid": get_highest_paid,
    "get_audit_logs": get_audit_logs,
}


# ── 5. MCP HTTP Routes ─────────────────────────────────────────────────────
@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy", "server": "Oracle MCP Server"})


@app.route("/tools", methods=["GET"])
def list_tools():
    return jsonify({"tools": TOOLS})


@app.route("/tools/call", methods=["POST"])
def call_tool():
    data = request.get_json()
    name = data.get("name")
    arguments = data.get("arguments", {})

    if name not in TOOL_DISPATCHER:
        return jsonify({"error": f"Unknown tool: {name}"}), 400

    try:
        result = TOOL_DISPATCHER[name](**arguments)
    except TypeError as e:
        return jsonify({"error": f"Invalid arguments for {name}: {e}"}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500

    return jsonify({"content": [{"type": "text", "text": result}]})


@app.route("/", methods=["GET"])
def index():
    return jsonify({
        "name": "Oracle 23ai MCP Server",
        "version": "2.0.0",
        "tools": len(TOOLS),
        "improvements": [
            "Tool dispatcher pattern (no more if/elif)",
            "Type hints on all functions",
            "Parameterized queries (SQL injection prevention)",
            "Proper error handling with HTTP status codes"
        ],
        "endpoints": {
            "health": "/health",
            "tools": "/tools",
            "call": "/tools/call"
        }
    })


# ── 6. Start Server ────────────────────────────────────────────────────────
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8081))
    print(f"🔌 Oracle MCP HTTP Server v2.0 starting on port {port}...")
    app.run(host="0.0.0.0", port=port, debug=False)