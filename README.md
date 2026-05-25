# 🔮 Ask My Database
> An AI-powered natural language interface for Oracle 23ai AND PostgreSQL 18. Ask questions in plain English, get instant answers — no SQL knowledge required.

![Python](https://img.shields.io/badge/Python-3.11-blue)
![Oracle](https://img.shields.io/badge/Oracle-23ai-red)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-18-blue)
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

Type a question in plain English → AI picks the right database → generates SQL → runs it → explains the result.

```
You:  Who has the highest salary?
AI:   🔴 Oracle 23ai → George Miller — $135,000

You:  Show me top performers with their names
AI:   🔴 Oracle 23ai → Alice Williams 4.9 ⭐, Helen Troy 4.9 ⭐, Jane Smith 4.8 ⭐

You:  SELECT first_name, salary FROM employees LIMIT 3
AI:   🐘 PostgreSQL 18 → George Miller $135,000, Edward Norton $125,000...
```

**Live Services:**
| Service | URL |
|---------|-----|
| 💬 AI Chat | https://ask-my-database-866872323487.northamerica-northeast1.run.app |
| 📊 Dashboard | https://oracle-dashboard-866872323487.northamerica-northeast1.run.app |
| 🔌 MCP Server v2.0 | https://oracle-mcp-server-866872323487.northamerica-northeast1.run.app |

---

## 🏗️ Architecture

```
User (Browser)
      │
      ├──► AI Chat App (Cloud Run) ──► Groq LLaMA 3.3 ──► Oracle 23ai
      │
      ├──► Admin Dashboard (Cloud Run) ──► Oracle 23ai (Static IP)
      │
      ├──► MCP Server v2.0 (Cloud Run) ──► Oracle 23ai
      │
      └──► Dual DB Assistant (local) ──► Oracle 23ai + PostgreSQL 18

Claude AI ──► MCP Protocol ──► Oracle 23ai (direct connection)
```

---

## 🗄️ Dual Database Support

### 🔴 Oracle 23ai (Primary)
8 tables with 60+ records and 5 automated triggers:

| Table | Records | Description |
|-------|---------|-------------|
| EMPLOYEES | 12 | Full profiles with job titles |
| DEPARTMENTS | 6 | IT, HR, Finance, Marketing, Sales, AI Research |
| JOBS | 12 | Job titles with salary bands |
| PROJECTS | 5 | Active enterprise projects |
| PERFORMANCE_REVIEWS | 10 | Employee ratings |
| SALARY_HISTORY | 9+ | Auto-logged salary changes |
| EMPLOYEE_AUDIT | Auto | Auto-populated by triggers |
| EMPLOYEE_PROJECTS | - | Project assignments |

### 🐘 PostgreSQL 18 (Secondary)
6 tables mirroring Oracle schema:

| Table | Records | Description |
|-------|---------|-------------|
| employees | 12 | Employee profiles |
| departments | 6 | Department data |
| jobs | 12 | Job titles |
| projects | 5 | Enterprise projects |
| performance_reviews | 10 | Employee ratings |
| salary_history | 9 | Salary changes |

### 🤖 AI Database Router
The AI automatically picks the right database based on your question:
```
"Who has the highest salary?"     → 🔴 Oracle 23ai
"pg: SELECT * FROM employees"     → 🐘 PostgreSQL 18
"oracle: SELECT * FROM EMPLOYEES" → 🔴 Oracle 23ai (forced)
```

---

## 🔧 Database Triggers (Oracle 23ai)

| Trigger | Event | Action |
|---------|-------|--------|
| `trg_salary_audit` | After SALARY UPDATE | Auto-logs to EMPLOYEE_AUDIT |
| `trg_salary_history` | After SALARY UPDATE | Auto-logs to SALARY_HISTORY |
| `trg_new_employee` | After INSERT | Auto-logs new hires |
| `trg_prevent_salary_cut` | Before UPDATE | Blocks salary decreases |
| `trg_employee_timestamp` | Before UPDATE | Auto-updates MODIFIED_BY |

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 💬 Natural Language to SQL | Ask questions in plain English |
| 🤖 Dual DB AI Router | AI picks Oracle or PostgreSQL automatically |
| 🧠 Conversation Memory | Remembers context across questions |
| 🔮 Auto Schema Detection | Reads schema from both databases |
| 🌐 Web Chat Interface | Beautiful dark-themed chat UI |
| 📊 Admin Dashboard | Charts, employee table, audit logs |
| ☁️ 3 Cloud Services | Chat, Dashboard, MCP on Cloud Run |
| 🔒 Static IP | Oracle VM permanent IP |
| 🔧 Query Optimizer | AI detects and fixes SQL issues |
| 📚 Schema Doc Generator | Auto-generates DB documentation |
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
| Primary DB | Oracle 23ai (Static IP on GCP) |
| Secondary DB | PostgreSQL 18 (GCP VM) |
| Deployment | Google Cloud Run (3 services) |
| Containerization | Docker |
| CI/CD | GitHub Actions |

---

## 🚀 Getting Started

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
PG_HOST=your_postgres_host
PG_PORT=5432
PG_DB=companydb
PG_USER=appuser
PG_PASSWORD=your_password
```

### Setup Databases
```bash
python3 setup_database.py    # Oracle - 8 tables + 60 records
python3 create_triggers.py   # Oracle - 5 automated triggers
python3 setup_postgres.py    # PostgreSQL - 6 tables + 60 records
```

### Run Services
```bash
python3 app.py        # AI Chat → http://localhost:8080
python3 dashboard.py  # Dashboard → http://localhost:8082
python3 dual_db.py    # Dual DB CLI assistant
```

---

## 📁 Project Structure

```
ask-my-database/
│
├── 🌐 Web Services
│   ├── app.py                   # AI Chat web app
│   ├── dashboard.py             # Admin dashboard
│   ├── oracle_mcp_http.py       # MCP Server v2.0
│   └── Dockerfile               # Container config
│
├── 🗄️ Database
│   ├── setup_database.py        # Oracle - 8 tables + 60 records
│   ├── create_triggers.py       # Oracle - 5 triggers
│   ├── setup_postgres.py        # PostgreSQL - 6 tables + 60 records
│   └── dual_db.py               # Dual DB AI assistant
│
├── 🔌 MCP
│   ├── oracle_mcp_server.py     # Local MCP server
│   └── test_mcp_client.py       # MCP tests
│
├── 🔬 Phase 2 — AI Engineering
│   ├── prompt_engineering.py
│   ├── structured_outputs.py
│   └── tool_use.py
│
├── 🏗️ Phase 3 — Projects
│   ├── query_optimizer.py
│   ├── schema_doc_generator.py
│   └── log_analyzer.py
│
├── 🧠 Phase 4 — Advanced AI
│   ├── rag_pipeline.py
│   ├── langchain_intro.py
│   ├── finetune_oracle.py
│   └── code_assistant.py
│
└── ⚙️ Config
    ├── requirements.txt
    ├── .env
    ├── .gitignore
    └── .github/workflows/python-app.yml
```

---

## 🗺️ Learning Roadmap

- [x] Phase 1 — Python basics
- [x] Phase 2 — AI API & Prompt Engineering
- [x] Phase 3 — Real Projects (4 tools)
- [x] Phase 4 — Advanced AI
  - [x] RAG Pipelines
  - [x] LangChain
  - [x] Fine-tuning with LoRA
  - [x] MCP Server v2.0 (deployed!)
- [x] Enterprise Oracle Database (8 tables, 5 triggers)
- [x] PostgreSQL 18 on GCP VM
- [x] Dual Database AI Router
- [x] Admin Dashboard (deployed!)
- [x] Static IP for Oracle VM
- [x] GitHub Actions CI/CD
- [x] Professional Wiki (12 pages)
- [ ] Next — FastAPI migration
- [ ] Next — Kubernetes deployment
- [ ] Next — OpenAI API integration

---

## 💼 Skills Demonstrated

```
Languages:     Python 3.11
AI/ML:         LLM APIs, Prompt Engineering, RAG, Vector Search,
               Tool Use, LangChain, Sentence Transformers,
               Fine-tuning (LoRA/PEFT), MCP Protocol
Databases:     Oracle 23ai (triggers, audit, relationships),
               PostgreSQL 18, SQLite, ChromaDB (Vector DB)
               Dual database AI routing
Cloud:         Google Cloud Run (3 services), GCP Compute Engine,
               Static IP, Firewall management
DevOps:        Docker, gcloud CLI, Git, GitHub Actions (CI/CD)
Frameworks:    Flask, LangChain, LangChain-Groq, HuggingFace
APIs:          Groq API (Llama 3.3), Anthropic MCP, Ollama
Security:      DB Triggers, Audit Trails, Log Analysis,
               Parameterized Queries, Anomaly Detection
```

---

## 👨‍💻 Author

**Kshitij Joshi**
- Oracle & SQL DBA → AI Engineer
- Built this entire project in 2 days from zero Python

```
Day 1 AM:  Oracle DBA, zero Python knowledge
Day 1 PM:  AI web app deployed on Google Cloud Run
Day 2 AM:  RAG, LangChain, Fine-tuning, MCP Server
Day 2 PM:  Dashboard, Triggers, 3 Cloud Run services
Day 3:     PostgreSQL 18 on GCP + Dual DB AI Router
```

---

## 📄 License

MIT License — free to use and modify.
