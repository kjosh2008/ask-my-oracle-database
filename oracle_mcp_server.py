import asyncio
import os
import json
import oracledb
from dotenv import load_dotenv
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp import types

load_dotenv()

# ── 1. Initialize MCP Server ───────────────────────────────────────────────
server = Server("oracle-dba-server")

# ── 2. Oracle Connection ───────────────────────────────────────────────────
def get_connection():
    return oracledb.connect(
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        dsn=os.getenv("DB_DSN")
    )


# ── 3. Define Tools (what Claude can call) ─────────────────────────────────
@server.list_tools()
async def list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="run_sql_query",
            description="Run a SQL query on the Oracle database and return results",
            inputSchema={
                "type": "object",
                "properties": {
                    "sql": {
                        "type": "string",
                        "description": "The SQL query to execute"
                    }
                },
                "required": ["sql"]
            }
        ),
        types.Tool(
            name="get_schema",
            description="Get the database schema - tables and columns",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        types.Tool(
            name="get_employee_count",
            description="Get the total number of employees",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        types.Tool(
            name="get_audit_logs",
            description="Get recent salary changes from audit table",
            inputSchema={
                "type": "object",
                "properties": {
                    "limit": {
                        "type": "integer",
                        "description": "Number of audit records to return (default 10)"
                    }
                }
            }
        ),
        types.Tool(
            name="get_highest_paid",
            description="Get the highest paid employees",
            inputSchema={
                "type": "object",
                "properties": {
                    "limit": {
                        "type": "integer",
                        "description": "Number of employees to return (default 3)"
                    }
                }
            }
        )
    ]


# ── 4. Implement Tools ─────────────────────────────────────────────────────
@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:

    # Tool 1: Run SQL Query
    if name == "run_sql_query":
        sql = arguments.get("sql", "")
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute(sql)
            columns = [desc[0] for desc in cursor.description]
            rows = cursor.fetchall()
            cursor.close()
            conn.close()

            if not rows:
                result = "No results found."
            else:
                # Format as table
                result = " | ".join(columns) + "\n"
                result += "-" * 50 + "\n"
                for row in rows:
                    result += " | ".join([str(v) if v is not None else "NULL" for v in row]) + "\n"

            return [types.TextContent(type="text", text=result)]

        except Exception as e:
            return [types.TextContent(type="text", text=f"SQL Error: {str(e)}")]

    # Tool 2: Get Schema
    elif name == "get_schema":
        try:
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT table_name 
                FROM all_tables 
                WHERE owner = UPPER(:1)
                ORDER BY table_name
            """, [os.getenv("DB_USER")])
            tables = cursor.fetchall()

            schema = "DATABASE SCHEMA\n" + "="*50 + "\n"
            for (table,) in tables:
                cursor.execute("""
                    SELECT column_name, data_type
                    FROM all_tab_columns
                    WHERE owner = UPPER(:1)
                    AND table_name = :2
                    ORDER BY column_id
                """, [os.getenv("DB_USER"), table])
                columns = cursor.fetchall()
                cols = ", ".join([f"{c[0]} ({c[1]})" for c in columns])
                schema += f"\nTable: {table}\nColumns: {cols}\n"

            cursor.close()
            conn.close()
            return [types.TextContent(type="text", text=schema)]

        except Exception as e:
            return [types.TextContent(type="text", text=f"Error: {str(e)}")]

    # Tool 3: Get Employee Count
    elif name == "get_employee_count":
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM EMPLOYEES")
            count = cursor.fetchone()[0]
            cursor.close()
            conn.close()
            return [types.TextContent(
                type="text",
                text=f"Total employees: {count}"
            )]
        except Exception as e:
            return [types.TextContent(type="text", text=f"Error: {str(e)}")]

    # Tool 4: Get Audit Logs
    elif name == "get_audit_logs":
        limit = arguments.get("limit", 10)
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute(f"""
                SELECT AUDIT_ID, EMPLOYEE_ID, ACTION,
                       OLD_SALARY, NEW_SALARY, CHANGED_BY, CHANGED_DATE
                FROM EMPLOYEE_AUDIT
                ORDER BY CHANGED_DATE DESC
                FETCH FIRST {limit} ROWS ONLY
            """)
            rows = cursor.fetchall()
            cursor.close()
            conn.close()

            if not rows:
                return [types.TextContent(type="text", text="No audit records found.")]

            result = f"RECENT AUDIT LOGS (last {limit})\n" + "="*50 + "\n"
            for row in rows:
                result += f"\nAudit ID: {row[0]}\n"
                result += f"Employee ID: {row[1]}\n"
                result += f"Action: {row[2]}\n"
                result += f"Old Salary: {row[3]}\n"
                result += f"New Salary: {row[4]}\n"
                result += f"Changed By: {row[5]}\n"
                result += f"Date: {row[6]}\n"
                result += "-"*30 + "\n"

            return [types.TextContent(type="text", text=result)]

        except Exception as e:
            return [types.TextContent(type="text", text=f"Error: {str(e)}")]

    # Tool 5: Get Highest Paid
    elif name == "get_highest_paid":
        limit = arguments.get("limit", 3)
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute(f"""
                SELECT FIRST_NAME, LAST_NAME, SALARY
                FROM EMPLOYEES
                WHERE SALARY IS NOT NULL
                ORDER BY SALARY DESC
                FETCH FIRST {limit} ROWS ONLY
            """)
            rows = cursor.fetchall()
            cursor.close()
            conn.close()

            if not rows:
                return [types.TextContent(type="text", text="No salary data found.")]

            result = f"TOP {limit} HIGHEST PAID EMPLOYEES\n" + "="*50 + "\n"
            for i, row in enumerate(rows, 1):
                result += f"{i}. {row[0]} {row[1]} — ${row[2]:,.2f}\n"

            return [types.TextContent(type="text", text=result)]

        except Exception as e:
            return [types.TextContent(type="text", text=f"Error: {str(e)}")]

    else:
        return [types.TextContent(type="text", text=f"Unknown tool: {name}")]


# ── 5. Run the MCP Server ──────────────────────────────────────────────────
async def main():
    print("🔌 Oracle DBA MCP Server starting...")
    print("📡 Waiting for Claude to connect...\n")

    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options()
        )

if __name__ == "__main__":
    asyncio.run(main())