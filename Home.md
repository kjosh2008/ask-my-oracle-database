# 🔴 Ask My Oracle Database — Wiki

Complete documentation for the AI-powered Oracle 23ai assistant.

## 🌐 Live Services

| Service | URL |
|---------|-----|
| 💬 AI Chat | https://ask-my-database-866872323487.northamerica-northeast1.run.app |
| 📊 Dashboard | https://oracle-dashboard-866872323487.northamerica-northeast1.run.app |
| 🔌 MCP Server v2.0 | https://oracle-mcp-server-866872323487.northamerica-northeast1.run.app |

## 🗄️ Database

| Setting | Value |
|---------|-------|
| Version | Oracle 23ai |
| VM | oracle-26ai-prod |
| Static IP | 34.19.157.215 |
| Tables | 8 tables, 60+ records |
| Triggers | 5 automated triggers |

## 📚 Wiki Pages

| Page | Description |
|------|-------------|
| [Home](Home) | Overview and quick links |
| [Setup-Guide](Setup-Guide) | Installation and daily startup |
| [Architecture](Architecture) | System design and data flow |
| [AI-Concepts](AI-Concepts) | Prompt engineering, RAG, MCP |
| [Oracle-Integration](Oracle-Integration) | Oracle 23ai connection guide |
| [Database-Triggers](Database-Triggers) | 5 automated Oracle triggers |
| [Fine-Tuning](Fine-Tuning) | LoRA fine-tuning guide |
| [MCP-Server](MCP-Server) | MCP Server v2.0 guide |
| [Deployment](Deployment) | Google Cloud Run deployment |
| [Security](Security) | Security best practices |
| [Code-Quality](Code-Quality) | Standards and checklists |
| [Troubleshooting](Troubleshooting) | Common errors and fixes |

## 🚀 Quick Start

```bash
git clone https://github.com/kjosh2008/ask-my-oracle-database.git
cd ask-my-oracle-database
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 setup_database.py
python3 create_triggers.py
python3 app.py
```

## 👨‍💻 Author

**Kshitij Joshi** — Oracle DBA turned AI Engineer in 3 days!