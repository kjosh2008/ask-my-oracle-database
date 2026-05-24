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

Type a question in plain English → AI generates Oracle SQL → runs it → explains the result in plain English.

```
You:  Who has the highest salary?
AI:   Jane Smith has the highest salary at $66,000.

You:  When was she hired?
AI:   Jane was hired on May 20, 2024.  ← AI remembers context!
```

**Live Demo:** https://ask-my-database-866872323487.northamerica-northeast1.run.app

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
      └──► Oracle 23ai (GCP VM) ──► Execute SQL Query
```

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 💬 Natural Language to SQL | Ask questions in plain English |
| 🧠 Conversation Memory | Remembers context across questions |
| 🔮 Auto Schema Detection | Reads Oracle schema automatically |
| 🌐 Web Chat Interface | Beautiful dark-themed chat UI |
| ☁️ Cloud Deployed | Running on Google Cloud Run |
| 🔒 Secure Credentials | Environment variables only |
| 🔧 Query Optimizer | AI detects and fixes SQL issues |
| 📚 Schema Doc Generator | Auto-generates DB documentation |
| 🛠️ Tool Use | AI smart routing to right functions |
| 🔐 Security Log Analyzer | Detects anomalies in audit logs |
| 🧬 RAG Pipeline | Vector search over DBA documentation |
| 🦜 LangChain Integration | Chains, memory, prompt templates |
| 🤖 Fine-tuning | LoRA fine-tuning on Oracle DBA data |
| 🔌 MCP Server | Claude connects directly to Oracle |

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
| Database | Oracle 23ai |
| Deployment | Google Cloud Run |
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

### Run locally
```bash
python3 app.py
```

Open **http://localhost:8080** in your browser.

---

## ☁️ Deploy to Google Cloud Run

```bash
gcloud run deploy ask-my-database \
  --source . \
  --region northamerica-northeast1 \
  --platform managed \
  --allow-unauthenticated \
  --set-env-vars DB_USER=xxx,DB_PASSWORD=xxx,DB_DSN=xxx,GROQ_API_KEY=xxx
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
├── 🔬 Phase 2 — AI Engineering Fundamentals
│   ├── prompt_engineering.py       # Lesson 1: Prompt Engineering
│   ├── structured_outputs.py       # Lesson 2: Structured JSON Outputs
│   └── tool_use.py                 # Lesson 3: Tool Use / Function Calling
│
├── 🏗️ Phase 3 — Real Projects
│   ├── query_optimizer.py          # AI-powered SQL optimizer
│   ├── schema_doc_generator.py     # Auto schema documentation
│   └── log_analyzer.py             # Security anomaly detection
│
├── 🧠 Phase 4 — Advanced AI
│   ├── rag_pipeline.py             # RAG with ChromaDB vector search
│   ├── langchain_intro.py          # LangChain chains and memory
│   ├── finetune_oracle.py          # LoRA fine-tuning on Oracle data
│   ├── oracle_mcp_server.py        # MCP server for Oracle
│   └── test_mcp_client.py          # MCP client tests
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
    ├── requirements.txt            # Python dependencies
    ├── .env                        # Secrets (never committed)
    ├── .gitignore                  # Git ignore rules
    └── .github/workflows/          # CI/CD pipeline
        └── python-app.yml
```

---

## 💡 Example Questions

```
Who has the highest salary?
Show me all employees hired this year
What is the average salary?
Show me all salary changes from the audit table
Who was hired most recently?
List employees earning more than $60,000
```

---

## 🧠 AI Concepts Covered

### Phase 2 — Core AI Engineering
| Concept | File | Description |
|---------|------|-------------|
| Prompt Engineering | `prompt_engineering.py` | Roles, formats, specificity |
| Structured Outputs | `structured_outputs.py` | Reliable JSON from AI |
| Tool Use | `tool_use.py` | AI smart function routing |

### Phase 3 — Real Projects
| Project | File | Description |
|---------|------|-------------|
| Text-to-SQL | `app.py` | Natural language → Oracle SQL |
| Query Optimizer | `query_optimizer.py` | AI SQL analysis and fixes |
| Schema Docs | `schema_doc_generator.py` | Auto-generate documentation |
| Log Analyzer | `log_analyzer.py` | Detect security anomalies |

### Phase 4 — Advanced AI
| Topic | File | Description |
|-------|------|-------------|
| RAG Pipeline | `rag_pipeline.py` | Vector search over documents |
| LangChain | `langchain_intro.py` | Chains, memory, templates |
| Fine-tuning | `finetune_oracle.py` | LoRA training on Oracle data |
| MCP Server | `oracle_mcp_server.py` | Claude ↔ Oracle direct connection |

---

## 🔌 MCP Server

Connect Claude directly to your Oracle database:

```bash
# Start MCP server
python3 oracle_mcp_server.py

# Test all tools
python3 test_mcp_client.py
```

Available MCP tools:
- `run_sql_query` — Execute any SQL
- `get_schema` — Read database schema
- `get_employee_count` — Count employees
- `get_audit_logs` — View salary changes
- `get_highest_paid` — Top earners

---

## 🤖 Fine-tuning

Train your own Oracle DBA AI model:

```bash
# Install fine-tuning packages
pip install transformers datasets peft accelerate trl huggingface_hub

# Run fine-tuning
python3 finetune_oracle.py
```

Uses LoRA — only trains 0.24% of parameters for efficiency!

---

## 🗺️ Learning Roadmap

- [x] **Phase 1** — Python basics
- [x] **Phase 2** — AI API & Prompt Engineering
  - [x] Prompt Engineering
  - [x] Structured JSON outputs
  - [x] Tool use / function calling
- [x] **Phase 3** — Real Projects
  - [x] Text-to-SQL web app (deployed!)
  - [x] AI Query Optimizer
  - [x] Schema Documentation Generator
  - [x] Log Analysis & Anomaly Detection
- [x] **Phase 4** — Advanced AI
  - [x] RAG Pipelines & Vector Search
  - [x] LangChain Framework
  - [x] Fine-tuning with LoRA
  - [x] MCP Server
  - [x] Job Preparation
- [ ] Next — Deploy MCP server to cloud
- [ ] Next — Add more Oracle tables and data
- [ ] Next — Build Claude Code integration

---

## 💼 Skills Demonstrated

```
Languages:     Python 3.11
AI/ML:         LLM APIs, Prompt Engineering, RAG, Vector Search,
               Tool Use, LangChain, Sentence Transformers,
               Fine-tuning (LoRA/PEFT), MCP Protocol
Databases:     Oracle 23ai, SQLite, ChromaDB (Vector DB)
Cloud:         Google Cloud Run, GCP Compute Engine
DevOps:        Docker, gcloud CLI, Git, GitHub Actions (CI/CD)
Frameworks:    Flask, LangChain, LangChain-Groq, HuggingFace
APIs:          Groq API (Llama 3.3), Anthropic MCP
Security:      Log Analysis, Anomaly Detection, Audit Trails
```

---

## 🔒 Security

- All secrets stored in `.env` — never committed
- `.gitignore` excludes sensitive files
- Credentials passed via environment variables
- GCP firewall rules restrict database access
- API keys rotated every 90 days

---

## 👨‍💻 Author

**Kshitij Joshi**
- Oracle & SQL DBA → AI Engineer
- Built this entire project in 2 days from zero Python
- Specializes in bridging enterprise databases with modern AI

```
Day 1 AM:  Oracle DBA, zero Python knowledge
Day 1 PM:  AI web app deployed on Google Cloud Run
Day 2:     RAG, LangChain, Fine-tuning, MCP Server
```

---

## 📄 License

MIT License — free to use and modify.
