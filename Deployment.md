# ☁️ Deployment

Google Cloud Run deployment guide for all 3 services.

## Live Services

| Service | URL |
|---------|-----|
| 💬 AI Chat | https://ask-my-database-866872323487.northamerica-northeast1.run.app |
| 📊 Dashboard | https://oracle-dashboard-866872323487.northamerica-northeast1.run.app |
| 🔌 MCP Server | https://oracle-mcp-server-866872323487.northamerica-northeast1.run.app |

## Prerequisites

```bash
# Install gcloud CLI
# Authenticate
gcloud auth login
gcloud config set project project-1caaf581-2331-41dd-8b0
```

## Deploy AI Chat App

```bash
gcloud run deploy ask-my-database \
  --source . \
  --region northamerica-northeast1 \
  --platform managed \
  --allow-unauthenticated \
  --set-env-vars DB_USER=appuser,DB_PASSWORD=Welcome1,\
DB_DSN=34.19.157.215:1521/pdb26,\
GROQ_API_KEY=your_key
```

## Deploy Dashboard

```bash
cp Dockerfile.dashboard Dockerfile
gcloud run deploy oracle-dashboard \
  --source . \
  --region northamerica-northeast1 \
  --platform managed \
  --allow-unauthenticated \
  --set-env-vars DB_USER=appuser,DB_PASSWORD=Welcome1,\
DB_DSN=34.19.157.215:1521/pdb26
cp Dockerfile.backup Dockerfile
```

## Deploy MCP Server

```bash
cp Dockerfile.mcp Dockerfile
gcloud run deploy oracle-mcp-server \
  --source . \
  --region northamerica-northeast1 \
  --platform managed \
  --allow-unauthenticated \
  --set-env-vars DB_USER=appuser,DB_PASSWORD=Welcome1,\
DB_DSN=34.19.157.215:1521/pdb26
cp Dockerfile.backup Dockerfile
```

## Update Environment Variables

```bash
gcloud run services update oracle-mcp-server \
  --region northamerica-northeast1 \
  --set-env-vars DB_DSN=NEW_IP:1521/pdb26
```

## Dockerfiles

| File | Service |
|------|---------|
| Dockerfile | AI Chat (app.py) |
| Dockerfile.dashboard | Dashboard (dashboard.py) |
| Dockerfile.mcp | MCP Server (oracle_mcp_http.py) |

## GitHub Actions CI/CD

`.github/workflows/python-app.yml` runs on every push:
- Install dependencies
- Run tests
- Lint checks
