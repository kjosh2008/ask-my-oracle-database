# 🔮 Ask My Database
> An AI-powered natural language interface for Oracle 23ai. Ask questions in plain English, get instant answers — no SQL knowledge required.

![Python](https://img.shields.io/badge/Python-3.11-blue)
![Oracle](https://img.shields.io/badge/Oracle-23ai-red)
![Flask](https://img.shields.io/badge/Flask-3.0-green)
![Cloud Run](https://img.shields.io/badge/GCP-Cloud%20Run-blue)
![Groq](https://img.shields.io/badge/AI-Groq%20Llama%203.3-orange)
![LangChain](https://img.shields.io/badge/LangChain-0.3-purple)
![ChromaDB](https://img.shields.io/badge/Vector%20DB-ChromaDB-green)
![MCP](https://img.shields.io/badge/MCP-Server%20v2.0-red)
![HuggingFace](https://img.shields.io/badge/HuggingFace-LoRA-yellow)
![CI](https://github.com/kjosh2008/ask-my-database/actions/workflows/python-app.yml/badge.svg)

---

## 🎯 What It Does

Type a question in plain English → AI generates Oracle SQL → runs it → explains the result.

```
You:  Which department has the highest budget?
AI:   The Sales department has the highest budget at $300,000.

You:  Who are the top performers there?
AI:   George Miller has the highest rating of 4.7 in Sales. ← remembers context!
```

**Live Services:**
- 💬 **AI Chat:** https://ask-my-database-866872323487.northamerica-northeast1.run.app
- 📊 **Dashboard:** https://oracle-dashboard-866872323487.northamerica-northeast1.run.app
- 🔌 **MCP Server:** https://oracle-mcp-server-866872323487.northamerica-northeast1.run.app

---

## 🏗️ Architecture

```
User (Browser)
      │
      ├──► AI Chat App (Cloud Run) ──► Groq API (Llama 3.3) ──► Oracle 23ai
      │
      ├──► Admin Dashboard (Cloud Run) ──► Oracle 23ai (Static IP)
      │
      └──► MCP Server v2.0 (Cloud Run) ──► Oracle 23ai

Claude AI ──► MCP Protocol ──► Oracle 23ai (direct connection)
```

---

## 🗄️ Enterprise Database Schema

8 tables with 60+ records and 5 automated triggers:

| Table | Records | Description |
|-------|---------|-------------|
| EMPLOYEES | 12 | Full profiles with job titles and salaries |
| DEPARTMENTS | 6 | IT, HR, Finance, Marketing, Sales, AI Research |
| JOBS | 12 | Job titles with min/max salary bands |
| PROJECTS | 5 | Active enterprise projects with budgets |
| PERFORMANCE_REVIEWS | 10 | Employee ratings and feedback |
| SALARY_HISTORY | 9+ | Historical salary changes (auto-logged) |
| EMPLOYEE_AUDIT | Auto | Audit trail (auto-populated by triggers) |
| EMPLOYEE_PROJECTS | - | Employee project assignments |

### 🔧 Database Triggers

| Trigger | Event | Action |
|---------|-------|--------|
| `trg_salary_audit` | After salary UPDATE | Auto-logs to EMPLOYEE_AUDIT |
| `trg_salary_history` | After salary UPDATE | Auto-logs to SALARY_HISTORY |
| `trg_new_employee` | After INSERT | Auto-logs new hires |
| `trg_prevent_salary_cut` | Before UPDATE | Blocks salary decreases |
| `trg_employee_timestamp` | Before UPDATE | Auto-updates MODIFIED_BY |

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 💬 Natural Language to SQL | Ask questions in plain English |
| 🧠 Conversation Memory | Remembers context across questions |
| 🔮 Auto Schema Detection | Reads Oracle schema automatically |
| 🌐 Web Chat Interface | Beautiful dark-themed chat UI |
| 📊 Admin Dashboard | Charts, employee table, audit logs |
| ☁️ 3 Cloud Services | Chat, Dashboard, MCP on Cloud Run |
| 🔒 Static IP | Oracle VM permanent IP — never changes |
| 🔧 Query Optimizer | AI detects and fixes SQL issues |
| 📚 Schema Doc Generator | Auto-generates DB documentation |
| 🛠️ Tool Use | AI smart routing to right functions |
| 🔐 Security Log Analyzer | Detects anomalies in audit logs |
| 🧬 RAG Pipeline | Vector search over DBA documentation |
| 🦜 LangChain | Chains, memory, prompt templates |
| 🤖 Fine-tuning | LoRA fine-tuning on Oracle DBA data |
| 🔌 MCP Server v2.0 | Claude connects directly to Oracle |
| 🤖 Code Assistant | Ollama-powered local code reviewer |
| 🗄️ DB Triggers | 5 automated Oracle triggers |
| 🔄 CI/CD | GitHub Actions pipeline |

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.11, Flask |
| AI Model | Groq API (Llama 3.3 70B) |
| Local AI | Ollama (Gemma4) |
| AI Framework | LangChain |
| Vector Database | ChromaDB |
| Embeddings | Sentence Transformers |
| Fine-tuning | HuggingFace, LoRA, PEFT, TRL |
| MCP Protocol | Anthropic MCP SDK |
| Database | Oracle 23ai (Static IP on GCP) |
| Deployment | Google Cloud Run (3 services) |
| Containerization | Docker |
| CI/CD | GitHub Actions |

---

## 🚀 Getting Started

### Prerequisites
- Python 3.11+
- Oracle database (local or remote)
- Groq API key — free at console.groq.com

### Installation

```bash
git clone https://github.com/kjosh2008/ask-my-database.git
cd ask-my-database
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### .env file
```
DB_USER=your_oracle_username
DB_PASSWORD=your_oracle_password
DB_DSN=localhost:1521/your_service_name
GROQ_API_KEY=your_groq_api_key
HF_TOKEN=your_huggingface_token
```

### Setup Database
```bash
python3 setup_database.py    # Creates 8 tables + 60 records
python3 create_triggers.py   # Creates 5 automated triggers
```

### Run Services Locally
```bash
python3 app.py        # AI Chat on http://localhost:8080
python3 dashboard.py  # Admin Dashboard on http://localhost:8082
python3 oracle_mcp_http.py  # MCP Server on http://localhost:8081
```

---

## ☁️ Deploy to Google Cloud Run

```bash
# AI Chat App
gcloud run deploy ask-my-database \
  --source . --region northamerica-northeast1 \
  --allow-unauthenticated \
  --set-env-vars DB_USER=xxx,DB_PASSWORD=xxx,DB_DSN=xxx,GROQ_API_KEY=xxx

# Admin Dashboard
gcloud run deploy oracle-dashboard \
  --source . --region northamerica-northeast1 \
  --allow-unauthenticated \
  --set-env-vars DB_USER=xxx,DB_PASSWORD=xxx,DB_DSN=xxx

# MCP Server
gcloud run deploy oracle-mcp-server \
  --source . --region northamerica-northeast1 \
  --allow-unauthenticated \
  --set-env-vars DB_USER=xxx,DB_PASSWORD=xxx,DB_DSN=xxx
```

---

## 🔌 MCP Server API v2.0

```bash
# Health check
curl https://oracle-mcp-server-866872323487.northamerica-northeast1.run.app/health

# List all tools
curl https://oracle-mcp-server-866872323487.northamerica-northeast1.run.app/tools

# Run a query
curl -X POST https://oracle-mcp-server-866872323487.northamerica-northeast1.run.app/tools/call \
  -H "Content-Type: application/json" \
  -d '{"name": "get_employee_count", "arguments": {}}'
```

**Available tools:** `run_sql_query` | `get_schema` | `get_employee_count` | `get_highest_paid` | `get_audit_logs`

**v2.0 improvements:** Tool dispatcher pattern, type hints, parameterized queries, HTTP error codes

---

## 📁 Project Structure

```
ask-my-database/
│
├── 🌐 Web Services
│   ├── app.py                   # AI Chat web app
│   ├── dashboard.py             # Admin dashboard
│   ├── oracle_mcp_http.py       # MCP Server v2.0 (cloud)
│   └── Dockerfile               # Container config
│
├── 🗄️ Database
│   ├── setup_database.py        # Creates 8 tables + 60 records
│   └── create_triggers.py       # Creates 5 Oracle triggers
│
├── 🔌 MCP
│   ├── oracle_mcp_server.py     # Local stdio MCP server
│   └── test_mcp_client.py       # MCP client tests
│
├── 🔬 Phase 2 — AI Engineering
│   ├── prompt_engineering.py    # Prompt Engineering
│   ├── structured_outputs.py    # Structured JSON Outputs
│   └── tool_use.py              # Tool Use / Function Calling
│
├── 🏗️ Phase 3 — Projects
│   ├── query_optimizer.py       # AI SQL optimizer
│   ├── schema_doc_generator.py  # Auto documentation
│   └── log_analyzer.py          # Security anomaly detection
│
├── 🧠 Phase 4 — Advanced AI
│   ├── rag_pipeline.py          # RAG with ChromaDB
│   ├── langchain_intro.py       # LangChain framework
│   ├── finetune_oracle.py       # LoRA fine-tuning
│   └── code_assistant.py        # Ollama code reviewer
│
└── ⚙️ Config
    ├── requirements.txt
    ├── .env
    ├── .gitignore
    └── .github/workflows/python-app.yml
```

---

## 💡 Example Questions

```
# HR & Employees
Who has the highest salary?
Show me all AI engineers and their salaries
Which employees earn more than the average salary?
Who works in Edmonton?

# Departments & Budget
Which department has the highest budget?
What is the total salary bill for each department?
Show me all departments and their employee count

# Performance
Who has the highest performance rating?
Show me top 3 performers with their names
Which employees did not meet their goals?

# Projects
What projects is the IT department working on?
Show me all active projects and their budgets

# Salary History
Which employees got a salary increase this year?
Show me all salary changes from the audit table
```

---

## 🗺️ Learning Roadmap

- [x] Phase 1 — Python basics
- [x] Phase 2 — AI API & Prompt Engineering
  - [x] Prompt Engineering
  - [x] Structured JSON outputs
  - [x] Tool use / function calling
- [x] Phase 3 — Real Projects
  - [x] Text-to-SQL web app (deployed!)
  - [x] AI Query Optimizer
  - [x] Schema Documentation Generator
  - [x] Log Analysis & Anomaly Detection
- [x] Phase 4 — Advanced AI
  - [x] RAG Pipelines & Vector Search
  - [x] LangChain Framework
  - [x] Fine-tuning with LoRA
  - [x] MCP Server v2.0 (deployed!)
  - [x] Local Code Assistant (Ollama)
- [x] Enterprise Database
  - [x] 8 tables with 60+ records
  - [x] 5 automated Oracle triggers
  - [x] Static IP for Oracle VM
- [x] Admin Dashboard (deployed!)
- [x] GitHub Actions CI/CD
- [x] Professional Wiki (11 pages)

---

## 💼 Skills Demonstrated

```
Languages:     Python 3.11
AI/ML:         LLM APIs, Prompt Engineering, RAG, Vector Search,
               Tool Use, LangChain, Sentence Transformers,
               Fine-tuning (LoRA/PEFT), MCP Protocol
Databases:     Oracle 23ai (triggers, constraints, relationships),
               SQLite, ChromaDB (Vector DB)
Cloud:         Google Cloud Run (3 services), GCP Compute Engine,
               Static IP, Firewall management
DevOps:        Docker, gcloud CLI, Git, GitHub Actions (CI/CD)
Frameworks:    Flask, LangChain, LangChain-Groq, HuggingFace
APIs:          Groq API (Llama 3.3), Anthropic MCP, Ollama
Security:      DB Triggers, Audit Trails, Log Analysis,
               Anomaly Detection, Parameterized Queries
```

---

## 🔒 Security

- All secrets in `.env` — never committed
- GCP firewall rules restrict database access
- Static IP assigned to Oracle VM
- Parameterized queries prevent SQL injection
- Oracle triggers enforce business rules
- API keys rotated every 90 days

---

## 👨‍💻 Author

**Kshitij Joshi**
- Oracle & SQL DBA → AI Engineer
- Built this entire project in 2 days from zero Python
- Specializes in bridging enterprise Oracle databases with modern AI

```
Day 1 AM:  Oracle DBA, zero Python knowledge
Day 1 PM:  AI web app deployed on Google Cloud Run
Day 2 AM:  RAG, LangChain, Fine-tuning, MCP Server
Day 2 PM:  Dashboard, Triggers, 3 Cloud Run services
```

---

## 📄 License

MIT License — free to use and modify.
