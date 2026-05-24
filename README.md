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
```bash
cp .env.example .env
```

Edit `.env` with your credentials:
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

## 📁 Project Structure

```
ask-my-database/
├── app.py              # Main Flask application
├── ask_database.py     # CLI version (terminal)
├── test_oracle.py      # Oracle connection test
├── requirements.txt    # Python dependencies
├── Dockerfile          # Container configuration
├── .env                # Secrets (not committed)
├── .gitignore          # Git ignore rules
└── README.md           # This file
```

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

---

## 📄 License

MIT License — feel free to use and modify for your own projects.
