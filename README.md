# 🔮 Ask My Database
> An AI-powered natural language interface for Oracle 23ai. Ask questions in plain English, get instant answers — no SQL knowledge required.

![Python](https://img.shields.io/badge/Python-3.11-blue)
![Oracle](https://img.shields.io/badge/Oracle-23ai-red)
![Flask](https://img.shields.io/badge/Flask-3.0-green)
![Cloud Run](https://img.shields.io/badge/GCP-Cloud%20Run-blue)
![Groq](https://img.shields.io/badge/AI-Groq%20Llama%203.3-orange)
![LangChain](https://img.shields.io/badge/LangChain-0.3-purple)
![ChromaDB](https://img.shields.io/badge/Vector%20DB-ChromaDB-green)
![MCP](https://img.shields.io/badge/MCP-Server-red)
![HuggingFace](https://img.shields.io/badge/HuggingFace-LoRA-yellow)
![CI](https://github.com/kjosh2008/ask-my-database/actions/workflows/python-app.yml/badge.svg)

---

## 🎯 What It Does

Type a question in plain English → AI generates Oracle SQL → runs it → explains the result.

```
You:  Which department has the highest budget?
AI:   The Sales department has the highest budget at $300,000.

You:  Who are the top performers in that department?
AI:   George Miller has a rating of 4.7, the highest in Sales.  ← AI remembers context!
```

**Live Demo:** https://ask-my-database-866872323487.northamerica-northeast1.run.app
**MCP Server:** https://oracle-mcp-server-866872323487.northamerica-northeast1.run.app

---

## 🏗️ Architecture

```
User (Browser)
      │
      ▼
Flask Web App (Google Cloud Run)
      │
      ├──► Groq API (Llama 3.3 70B) ──► Generate SQL + Explain Results
      │
      └──► Oracle 23ai (GCP VM - Static IP) ──► Execute SQL Query

Claude AI ──► MCP Server (Cloud Run) ──► Oracle 23ai
```

---

## 🗄️ Enterprise Database Schema

8 tables with 60+ records of realistic enterprise data:

| Table | Records | Description |
|-------|---------|-------------|
| EMPLOYEES | 12 | Full employee profiles with job titles |
| DEPARTMENTS | 6 | IT, HR, Finance, Marketing, Sales, AI Research |
| JOBS | 12 | Job titles with salary bands |
| PROJECTS | 5 | Active enterprise projects |
| PERFORMANCE_REVIEWS | 10 | Employee ratings and feedback |
| SALARY_HISTORY | 9 | Historical salary changes |
| EMPLOYEE_AUDIT | - | Audit trail for changes |
| EMPLOYEE_PROJECTS | - | Employee project assignments |

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 💬 Natural Language to SQL | Ask questions in plain English |
| 🧠 Conversation Memory | Remembers context across questions |
| 🔮 Auto Schema Detection | Reads Oracle schema automatically |
| 🌐 Web Chat Interface | Beautiful dark-themed chat UI |
| ☁️ Cloud Deployed | Running on Google Cloud Run |
| 🔒 Static IP | Oracle VM has permanent IP (never changes) |
| 🔧 Query Optimizer | AI detects and fixes SQL issues |
| 📚 Schema Doc Generator | Auto-generates DB documentation |
| 🛠️ Tool Use | AI smart routing to right functions |
| 🔐 Security Log Analyzer | Detects anomalies in audit logs |
| 🧬 RAG Pipeline | Vector search over DBA documentation |
| 🦜 LangChain Integration | Chains, memory, prompt templates |
| 🤖 Fine-tuning | LoRA fine-tuning on Oracle DBA data |
| 🔌 MCP Server | Claude connects directly to Oracle (deployed!) |

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.11, Flask |
| AI Model | Groq API (Llama 3.3 70B) |
| AI Framework | LangChain |
| Vector Database | ChromaDB |
| Embeddings | Sentence Transformers |
| Fine-tuning | HuggingFace, LoRA, PEFT, TRL |
| MCP Protocol | Anthropic MCP SDK |
| Database | Oracle 23ai (Static IP on GCP) |
| Deployment | Google Cloud Run (2 services) |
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
# Clone the repo
git clone https://github.com/kjosh2008/ask-my-database.git
cd ask-my-database

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env
# Edit .env with your credentials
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
# Creates all 8 tables with sample data
python3 setup_database.py
```

### Run locally
```bash
python3 app.py
```

Open **http://localhost:8080** in your browser.

---

## ☁️ Deploy to Google Cloud Run

```bash
# Deploy main app
gcloud run deploy ask-my-database \
  --source . \
  --region northamerica-northeast1 \
  --platform managed \
  --allow-unauthenticated \
  --set-env-vars DB_USER=xxx,DB_PASSWORD=xxx,DB_DSN=xxx,GROQ_API_KEY=xxx

# Deploy MCP server
gcloud run deploy oracle-mcp-server \
  --source . \
  --region northamerica-northeast1 \
  --platform managed \
  --allow-unauthenticated \
  --set-env-vars DB_USER=xxx,DB_PASSWORD=xxx,DB_DSN=xxx
```

---

## 📁 Project Structure

```
ask-my-database/
│
├── 🌐 Web Application
│   ├── app.py                      # Main Flask web app
│   └── Dockerfile                  # Container config
│
├── 🗄️ Database
│   └── setup_database.py           # Creates all 8 tables + sample data
│
├── 🔌 MCP Server
│   ├── oracle_mcp_server.py        # Local stdio MCP server
│   ├── oracle_mcp_http.py          # Cloud-deployed HTTP MCP server
│   ├── Dockerfile.mcp              # MCP server container
│   └── test_mcp_client.py          # MCP client tests
│
├── 🔬 Phase 2 — AI Engineering
│   ├── prompt_engineering.py       # Prompt Engineering lessons
│   ├── structured_outputs.py       # Structured JSON Outputs
│   └── tool_use.py                 # Tool Use / Function Calling
│
├── 🏗️ Phase 3 — Real Projects
│   ├── query_optimizer.py          # AI SQL optimizer
│   ├── schema_doc_generator.py     # Auto schema documentation
│   └── log_analyzer.py             # Security anomaly detection
│
├── 🧠 Phase 4 — Advanced AI
│   ├── rag_pipeline.py             # RAG with ChromaDB
│   ├── langchain_intro.py          # LangChain framework
│   └── finetune_oracle.py          # LoRA fine-tuning
│
├── 🔧 Utilities
│   ├── ask_database.py             # CLI version
│   └── test_oracle.py              # Oracle connection test
│
├── 📚 Documentation
│   ├── DATABASE_DOCUMENTATION.md   # Auto-generated DB docs
│   └── README.md                   # This file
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
# Department & Budget
Which department has the highest budget?
Show me all departments and their budgets
What is the total salary bill for each department?

# Employees
Show me all AI engineers and their salaries
Which employees earn more than the average salary?
Who works in Edmonton?
Who has been with the company the longest?

# Performance
Who has the highest performance rating?
Show me top 3 performers with their names
Which employees did not meet their goals?

# Salary
Which employees got a salary increase this year?
What is the average salary by department?
Show me salary history for all employees

# Projects
What projects is the IT department working on?
Show me all active projects and their budgets
Which projects are over budget?
```

---

## 🔌 MCP Server API

**Base URL:** https://oracle-mcp-server-866872323487.northamerica-northeast1.run.app

```bash
# Health check
curl https://oracle-mcp-server-866872323487.northamerica-northeast1.run.app/health

# List tools
curl https://oracle-mcp-server-866872323487.northamerica-northeast1.run.app/tools

# Call a tool
curl -X POST https://oracle-mcp-server-866872323487.northamerica-northeast1.run.app/tools/call \
  -H "Content-Type: application/json" \
  -d '{"name": "get_employee_count", "arguments": {}}'
```

Available tools: `run_sql_query` | `get_schema` | `get_employee_count` | `get_highest_paid` | `get_audit_logs`

---

## 🧠 AI Concepts Covered

| Phase | Concept | File |
|-------|---------|------|
| 2 | Prompt Engineering | `prompt_engineering.py` |
| 2 | Structured Outputs | `structured_outputs.py` |
| 2 | Tool Use | `tool_use.py` |
| 3 | Text-to-SQL | `app.py` |
| 3 | Query Optimizer | `query_optimizer.py` |
| 3 | Schema Docs | `schema_doc_generator.py` |
| 3 | Log Analyzer | `log_analyzer.py` |
| 4 | RAG Pipeline | `rag_pipeline.py` |
| 4 | LangChain | `langchain_intro.py` |
| 4 | Fine-tuning | `finetune_oracle.py` |
| 4 | MCP Server | `oracle_mcp_server.py` |

---

## 🗺️ Learning Roadmap

- [x] Phase 1 — Python basics
- [x] Phase 2 — AI API & Prompt Engineering
- [x] Phase 3 — Real Projects (4 tools)
- [x] Phase 4 — Advanced AI
  - [x] RAG Pipelines
  - [x] LangChain
  - [x] Fine-tuning with LoRA
  - [x] MCP Server (local + cloud deployed!)
- [x] Enterprise Database (8 tables, 60+ records)
- [x] Static IP for Oracle VM
- [x] GitHub Actions CI/CD
- [x] Professional Wiki (11 pages)
- [ ] Next — Claude Code integration
- [ ] Next — Add database triggers
- [ ] Next — Build admin dashboard

---

## 💼 Skills Demonstrated

```
Languages:     Python 3.11
AI/ML:         LLM APIs, Prompt Engineering, RAG, Vector Search,
               Tool Use, LangChain, Sentence Transformers,
               Fine-tuning (LoRA/PEFT), MCP Protocol
Databases:     Oracle 23ai, SQLite, ChromaDB (Vector DB)
               Schema design, relationships, constraints
Cloud:         Google Cloud Run (2 services), GCP Compute Engine
               Static IP reservation, firewall management
DevOps:        Docker, gcloud CLI, Git, GitHub Actions (CI/CD)
Frameworks:    Flask, LangChain, LangChain-Groq, HuggingFace
APIs:          Groq API (Llama 3.3), Anthropic MCP
Security:      Log Analysis, Anomaly Detection, Audit Trails
```

---

## 🔒 Security

- All secrets in `.env` — never committed
- `.gitignore` excludes sensitive files
- GCP firewall rules restrict database access
- Static IP assigned to Oracle VM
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
Day 2 PM:  Enterprise DB (8 tables), MCP deployed to cloud
```

---

## 📄 License

MIT License — free to use and modify.
