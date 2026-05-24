# 🔮 Ask My Database
> An AI-powered natural language interface for Oracle databases. Ask questions in plain English and get instant answers — no SQL knowledge required.

![Python](https://img.shields.io/badge/Python-3.11-blue)
![Oracle](https://img.shields.io/badge/Oracle-23ai-red)
![Flask](https://img.shields.io/badge/Flask-3.0-green)
![Cloud Run](https://img.shields.io/badge/GCP-Cloud%20Run-blue)
![Groq](https://img.shields.io/badge/AI-Groq%20Llama%203.3-orange)
![LangChain](https://img.shields.io/badge/LangChain-0.3-purple)
![ChromaDB](https://img.shields.io/badge/ChromaDB-Vector%20DB-green)

---

## 🎯 What It Does

Type a question in plain English → AI generates Oracle SQL → runs it → explains the result.

**Example:**
```
You:  Who has the highest salary?
AI:   Jane Smith has the highest salary at $66,000.

You:  When was she hired?
AI:   Jane was hired on May 20, 2024.
```

---

## 🏗️ Architecture

```
User (Browser)
     │
     ▼
Flask Web App (Cloud Run)
     │
     ├──► Groq API (Llama 3.3) ──► Generate SQL + Explain Results
     │
     └──► Oracle 23ai (GCP VM) ──► Run SQL Query
```

---

## ✨ Features

- 💬 **Natural Language to SQL** — Ask questions in plain English
- 🧠 **Conversation Memory** — Remembers context across questions
- 🔮 **Auto Schema Detection** — Reads your Oracle schema automatically
- 🌐 **Web Chat Interface** — Beautiful dark-themed chat UI
- ☁️ **Cloud Deployed** — Runs on Google Cloud Run
- 🔒 **Secure Credentials** — Environment variables, no hardcoded secrets
- 🔧 **Query Optimizer** — AI-powered SQL optimization tool
- 📚 **Schema Doc Generator** — Auto-generates database documentation
- 🛠️ **Tool Use / Function Calling** — AI smart routing to right functions
- 🔐 **Security Log Analyzer** — Detects anomalies in Oracle audit logs
- 🧬 **RAG Pipeline** — Vector search over Oracle DBA documentation
- 🦜 **LangChain Integration** — Multi-step chains and conversation memory

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python, Flask |
| AI Model | Groq API (Llama 3.3 70B) |
| AI Framework | LangChain |
| Vector Database | ChromaDB |
| Embeddings | Sentence Transformers |
| Database | Oracle 23ai |
| Deployment | Google Cloud Run |
| Containerization | Docker |

---

## 🚀 Getting Started

### Prerequisites
- Python 3.11+
- Oracle database (local or remote)
- Groq API key (free at console.groq.com)

### Installation

**1. Clone the repo**
```bash
git clone https://github.com/kjosh2008/ask-my-database.git
cd ask-my-database
```

**2. Create virtual environment**
```bash
python3 -m venv venv
source venv/bin/activate
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

**4. Create .env file**
```
DB_USER=your_oracle_username
DB_PASSWORD=your_oracle_password
DB_DSN=localhost:1521/your_service_name
GROQ_API_KEY=your_groq_api_key
```

**5. Run locally**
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
│   ├── app.py                      # Main Flask web application
│   └── Dockerfile                  # Container configuration
│
├── 🔬 Phase 2 — Prompt Engineering & API
│   ├── prompt_engineering.py       # Lesson 1: Prompt Engineering
│   ├── structured_outputs.py       # Lesson 2: Structured JSON Outputs
│   └── tool_use.py                 # Lesson 3: Tool Use / Function Calling
│
├── 🏗️ Phase 3 — Projects
│   ├── query_optimizer.py          # Project 1: AI Query Optimizer
│   ├── schema_doc_generator.py     # Project 2: Schema Doc Generator
│   └── log_analyzer.py            # Project 3: Log Analysis & Anomaly Detection
│
├── 🧠 Phase 4 — Advanced AI
│   ├── rag_pipeline.py             # RAG Pipeline with ChromaDB
│   └── langchain_intro.py          # LangChain Framework
│
├── 📚 Documentation
│   ├── DATABASE_DOCUMENTATION.md   # Auto-generated database docs
│   └── README.md                   # This file
│
└── ⚙️ Config
    ├── requirements.txt            # Python dependencies
    ├── .env                        # Secrets (not committed)
    └── .gitignore                  # Git ignore rules
```

---

## 💡 Example Questions

```
Who has the highest salary?
Show me all employees hired this year
What is the average salary by department?
Show me all salary changes from the audit table
Who was hired most recently?
List employees earning more than $60,000
```

---

## 🧠 AI Engineering Concepts Covered

### Phase 2 — Core AI Engineering
| Concept | File | Description |
|---------|------|-------------|
| Prompt Engineering | `prompt_engineering.py` | Vague vs specific, roles, output formats |
| Structured Outputs | `structured_outputs.py` | Making AI return parseable JSON |
| Tool Use | `tool_use.py` | AI smart routing to right functions |

### Phase 3 — Real Projects
| Project | File | Description |
|---------|------|-------------|
| Text-to-SQL | `app.py` | Natural language → Oracle SQL |
| Query Optimizer | `query_optimizer.py` | AI detects and fixes SQL issues |
| Schema Docs | `schema_doc_generator.py` | Auto-generate DB documentation |
| Log Analyzer | `log_analyzer.py` | Detect security anomalies in audit logs |

### Phase 4 — Advanced
| Topic | File | Description |
|-------|------|-------------|
| RAG Pipeline | `rag_pipeline.py` | Vector search over DBA documents |
| LangChain | `langchain_intro.py` | Chains, memory, prompt templates |

---

## 🗺️ Learning Roadmap

- [x] **Phase 1** — Python basics (virtual env, packages, syntax)
- [x] **Phase 2** — AI API & Prompt Engineering
  - [x] Prompt Engineering fundamentals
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
  - [x] Job Preparation
- [ ] **Next** — Fine-tuning open source models
- [ ] **Next** — Building MCP servers

---

## 🔒 Security Notes

- Never commit `.env` file to GitHub
- Rotate API keys regularly
- Use GCP Secret Manager for production deployments
- Restrict Oracle firewall rules to known IP ranges

---

## 💼 Skills Demonstrated

```
Languages:     Python 3.11
AI/ML:         LLM APIs, Prompt Engineering, RAG, Vector Search,
               Tool Use, LangChain, Sentence Transformers
Databases:     Oracle 23ai, SQLite, ChromaDB (Vector DB)
Cloud:         Google Cloud Run, GCP Compute Engine
DevOps:        Docker, gcloud CLI, Git, GitHub
Frameworks:    Flask, LangChain, LangChain-Groq
APIs:          Groq API (Llama 3.3), Anthropic API
Security:      Log Analysis, Anomaly Detection, Audit Trails
```

---

## 👨‍💻 Author

**Kshitij Joshi**
- Oracle & SQL DBA turned AI Engineer
- Built this entire project in 2 days from zero Python knowledge
- Specializes in bridging enterprise databases with modern AI

**Learning Journey:**
```
Day 1 AM:  Oracle DBA with zero Python
Day 1 PM:  Built and deployed AI web app on Google Cloud Run
Day 2:     RAG pipelines, LangChain, job-ready AI Engineer
```

---

## 📄 License

MIT License — feel free to use and modify for your own projects.
