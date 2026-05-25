# ✅ Code Quality

Standards and best practices for this project.

## Python Standards

### Type Hints
```python
# Always add type hints
def get_employee_count() -> str:
    ...

def run_sql_query(sql: str) -> str:
    ...

def get_highest_paid(limit: int = 3) -> str:
    ...
```

### Error Handling
```python
# Always wrap database calls
def get_data():
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM EMPLOYEES")
        return cursor.fetchall()
    except oracledb.Error as e:
        return f"Database error: {str(e)}"
    finally:
        cursor.close()
        conn.close()
```

### Parameterized Queries
```python
# ALWAYS use parameterized queries
cursor.execute(
    "SELECT * FROM EMPLOYEES WHERE DEPT_ID = :1",
    [dept_id]
)
```

## Design Patterns

### Tool Dispatcher (MCP Server)
```python
# Instead of if/elif blocks
TOOL_DISPATCHER = {
    "get_employees": get_employees,
    "get_schema": get_schema,
}
result = TOOL_DISPATCHER[tool_name](**arguments)
```

### Environment Variables
```python
# Always use environment variables
import os
from dotenv import load_dotenv
load_dotenv()

DB_USER = os.getenv("DB_USER")
```

## Code Review Checklist

- [ ] Type hints on all functions
- [ ] Error handling with try/except
- [ ] Parameterized queries (no f-strings in SQL)
- [ ] Environment variables for secrets
- [ ] No hardcoded credentials
- [ ] Functions have single responsibility
- [ ] Comments for complex logic

## AI Code Assistant

Use the local code assistant for reviews:

```bash
python3 code_assistant.py
```

Commands:
```
improve app.py          # Get improvement suggestions
explain oracle_mcp_http.py  # Understand the code
tests app.py            # Generate unit tests
ask What security issues exist?
```
