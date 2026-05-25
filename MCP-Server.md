# 🔌 MCP Server v2.0

Model Context Protocol — Claude AI connects directly to Oracle 23ai.

## Live URL

```
https://oracle-mcp-server-866872323487.northamerica-northeast1.run.app
```

## What is MCP?

MCP (Model Context Protocol) by Anthropic allows AI models like Claude to use external tools. Our MCP server exposes Oracle database operations as tools Claude can call directly.

## v2.0 Improvements

- ✅ Tool dispatcher pattern (no more if/elif)
- ✅ Type hints on all functions
- ✅ Parameterized queries (SQL injection prevention)
- ✅ Proper HTTP error codes (400, 500)

## Available Tools

| Tool | Description |
|------|-------------|
| `run_sql_query` | Execute any SQL query |
| `get_schema` | Get all tables and columns |
| `get_employee_count` | Count active employees |
| `get_highest_paid` | Top N highest paid employees |
| `get_audit_logs` | Recent salary changes |

## API Endpoints

```bash
# Health check
GET /health
→ {"status": "healthy", "server": "Oracle MCP Server"}

# List tools
GET /tools
→ {"tools": [...]}

# Call a tool
POST /tools/call
→ {"content": [{"type": "text", "text": "..."}]}

# Server info
GET /
→ {"name": "...", "version": "2.0.0", ...}
```

## Example Calls

```bash
# Health check
curl https://oracle-mcp-server-866872323487.northamerica-northeast1.run.app/health

# Get employee count
curl -X POST https://oracle-mcp-server-866872323487.northamerica-northeast1.run.app/tools/call \
  -H "Content-Type: application/json" \
  -d '{"name": "get_employee_count", "arguments": {}}'

# Get top 3 highest paid
curl -X POST https://oracle-mcp-server-866872323487.northamerica-northeast1.run.app/tools/call \
  -H "Content-Type: application/json" \
  -d '{"name": "get_highest_paid", "arguments": {"limit": 3}}'

# Run custom SQL
curl -X POST https://oracle-mcp-server-866872323487.northamerica-northeast1.run.app/tools/call \
  -H "Content-Type: application/json" \
  -d '{"name": "run_sql_query", "arguments": {"sql": "SELECT COUNT(*) FROM EMPLOYEES"}}'
```

## Tool Dispatcher Pattern

```python
TOOL_DISPATCHER = {
    "run_sql_query": run_sql_query,
    "get_schema": get_schema,
    "get_employee_count": get_employee_count,
    "get_highest_paid": get_highest_paid,
    "get_audit_logs": get_audit_logs,
}

@app.route("/tools/call", methods=["POST"])
def call_tool():
    name = request.json.get("name")
    arguments = request.json.get("arguments", {})
    result = TOOL_DISPATCHER[name](**arguments)
    return jsonify({"content": [{"type": "text", "text": result}]})
```

## Deploy

```bash
cp Dockerfile.mcp Dockerfile
gcloud run deploy oracle-mcp-server \
  --source . \
  --region northamerica-northeast1 \
  --allow-unauthenticated \
  --set-env-vars DB_USER=appuser,DB_PASSWORD=Welcome1,DB_DSN=34.19.157.215:1521/pdb26
cp Dockerfile.backup Dockerfile
```
