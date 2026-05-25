# 🏗️ Architecture

## High-Level Architecture

```
User (Browser)
      │
      ├──► AI Chat App (Cloud Run)
      │         ├──► Groq API (LLaMA 3.3 70B) ──► Generate SQL
      │         └──► Oracle 23ai (Static IP) ──► Execute SQL
      │
      ├──► Admin Dashboard (Cloud Run)
      │         └──► Oracle 23ai ──► Real-time data
      │
      └──► MCP Server v2.0 (Cloud Run)
                └──► Oracle 23ai ──► Tool execution

Claude AI ──► MCP Protocol ──► Oracle 23ai
Local: dual_db.py ──► Oracle 23ai + PostgreSQL 18
Local: code_assistant.py ──► Ollama (Gemma4)
```

## Components

### 1. AI Chat App (app.py)
- Framework: Flask
- AI: Groq LLaMA 3.3 70B
- Database: Oracle 23ai
- Features: Natural language to SQL, conversation memory

### 2. Admin Dashboard (dashboard.py)
- Framework: Flask + Chart.js
- Database: Oracle 23ai
- Features: Real-time stats, charts, employee table, salary history

### 3. MCP Server v2.0 (oracle_mcp_http.py)
- Protocol: Anthropic MCP over HTTP
- Pattern: Tool dispatcher (no if/elif)
- Tools: run_sql_query, get_schema, get_employee_count, get_highest_paid, get_audit_logs

### 4. Code Assistant (code_assistant.py)
- AI: Ollama (Gemma4 local)
- Reads 32 project files
- Commands: ask, explain, improve, tests

## Database Architecture

```
Oracle 23ai (Primary — Static IP: 34.19.157.215)
─────────────────────────────────────────────────
EMPLOYEES         (12 records)
DEPARTMENTS       (6 records)
JOBS              (12 records)
PROJECTS          (5 records)
PERFORMANCE_REVIEWS (10 records)
SALARY_HISTORY    (auto-populated by triggers)
EMPLOYEE_AUDIT    (auto-populated by triggers)
EMPLOYEE_PROJECTS (ready for data)

5 Automated Triggers:
  trg_salary_audit
  trg_salary_history
  trg_new_employee
  trg_prevent_salary_cut
  trg_employee_timestamp
```

## Cloud Infrastructure

```
Google Cloud Platform (northamerica-northeast1)
├── oracle-26ai-prod VM (n2-standard-16)
│   └── Oracle 23ai — Static IP: 34.19.157.215
├── oracle-26ai-dr VM (n2-standard-16)
│   └── Oracle 23ai DR — Static IP: 34.152.34.31
└── Cloud Run Services
    ├── ask-my-database (AI Chat)
    ├── oracle-dashboard (Dashboard)
    └── oracle-mcp-server (MCP Server v2.0)
```

## AI Pipeline

```
User Question
      │
      ▼
Schema Detection (Oracle 23ai)
      │
      ▼
Prompt Engineering (LLaMA 3.3 70B)
      │
      ▼
SQL Generation
      │
      ▼
Query Execution (Oracle 23ai)
      │
      ▼
Result Explanation (LLaMA 3.3 70B)
      │
      ▼
User Response
```

## Security

- Secrets in `.env` — never committed
- Parameterized queries — prevent SQL injection
- GCP firewall rules — restrict port access
- Static IP — consistent access control
- Oracle triggers — enforce business rules
