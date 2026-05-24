# 🔮 Ask My Database
> An AI-powered natural language interface for Oracle databases. Ask questions in plain English and get instant answers — no SQL knowledge required.

![Python](https://img.shields.io/badge/Python-3.11-blue)
![Oracle](https://img.shields.io/badge/Oracle-23ai-red)
![Flask](https://img.shields.io/badge/Flask-3.0-green)
![Cloud Run](https://img.shields.io/badge/GCP-Cloud%20Run-blue)
![Groq](https://img.shields.io/badge/AI-Groq%20Llama%203.3-orange)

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

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python, Flask |
| AI Model | Groq API (Llama 3.3 70B) |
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
├── app.py                      # Main Flask web application
├── ask_database.py             # CLI version (terminal)
├── test_oracle.py              # Oracle connection test
│
├── prompt_engineering.py       # Phase 2 - Lesson 1: Prompt Engineering
├── structured_outputs.py       # Phase 2 - Lesson 2: Structured JSON Outputs
├── tool_use.py                 # Phase 2 - Lesson 3: Tool Use / Function Calling
│
├── query_optimizer.py          # Phase 3 - Project 1: AI Query Optimizer
├── schema_doc_generator.py     # Phase 3 - Project 2: Schema Doc Generator
│
├── DATABASE_DOCUMENTATION.md   # Auto-generated database documentation
├── requirements.txt            # Python dependencies
├── Dockerfile                  # Container configuration
├── .env                        # Secrets (not committed)
├── .gitignore                  # Git ignore rules
└── README.md                   # This file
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

| Concept | File | Description |
|---------|------|-------------|
| Prompt Engineering | `prompt_engineering.py` | Vague vs specific prompts, roles, formats |
| Structured Outputs | `structured_outputs.py` | Making AI return parseable JSON |
| Tool Use | `tool_use.py` | AI smart routing to right functions |
| Text-to-SQL | `app.py` | Natural language to Oracle SQL |
| Query Optimization | `query_optimizer.py` | AI-powered SQL optimization |
| Schema Documentation | `schema_doc_generator.py` | Auto-generate DB documentation |

---

## 🔒 Security Notes

- Never commit `.env` file to GitHub
- Rotate API keys regularly
- Use GCP Secret Manager for production deployments
- Restrict Oracle firewall rules to known IP ranges

---

## 👨‍💻 Author

**Kshitij Joshi**
- Oracle & SQL DBA turned AI Engineer
- Built this project to bridge enterprise databases with modern AI
- Learning Journey: Oracle DBA → Python → AI Engineer in one session!

---

## 🗺️ Roadmap

- [x] Phase 1 — Python basics
- [x] Phase 2 — Claude/Groq API & Prompt Engineering
- [x] Phase 3 — Projects (Text-to-SQL, Query Optimizer, Schema Docs)
- [ ] Phase 3 — Log Analysis & Anomaly Detection
- [ ] Phase 4 — pgvector & RAG pipelines
- [ ] Phase 4 — LangChain / LlamaIndex
- [ ] Phase 4 — Job preparation

---

## 📄 License

MIT License — feel free to use and modify for your own projects.
