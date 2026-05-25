# 📖 Setup Guide

## Prerequisites
- Python 3.11+
- Oracle 23ai database
- Groq API key — free at console.groq.com
- Google Cloud account

## Installation

```bash
git clone https://github.com/kjosh2008/ask-my-oracle-database.git
cd ask-my-oracle-database
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

DB_USER=appuser
DB_PASSWORD=Welcome1
DB_DSN=localhost:1521/pdb26
GROQ_API_KEY=your_groq_api_key
HF_TOKEN=your_huggingface_token

## Database Setup

```bash
python3 setup_database.py    # 8 tables + 60 records
python3 create_triggers.py   # 5 automated triggers
```

## Daily Startup

### Step 1 — Start Oracle VM
```bash
gcloud compute instances start oracle-26ai-prod \
  --zone=northamerica-northeast1-a
```

### Step 2 — Start SSH Tunnel
```bash
gcloud compute ssh oracle-26ai-prod \
  --zone=northamerica-northeast1-a \
  -- -L 1521:localhost:1521 -N
```

### Step 3 — Run Services
```bash
source venv/bin/activate
python3 app.py        # AI Chat → localhost:8080
python3 dashboard.py  # Dashboard → localhost:8082
```

## Daily Shutdown
```bash
gcloud compute instances stop oracle-26ai-prod \
  --zone=northamerica-northeast1-a
gcloud compute instances stop oracle-26ai-dr \
  --zone=northamerica-northeast1-a
```

## Live Services

| Service | URL |
|---------|-----|
| 💬 AI Chat | ask-my-database-866872323487.northamerica-northeast1.run.app |
| 📊 Dashboard | oracle-dashboard-866872323487.northamerica-northeast1.run.app |
| 🔌 MCP Server | oracle-mcp-server-866872323487.northamerica-northeast1.run.app |

## Environment Variables

Create `.env` file: