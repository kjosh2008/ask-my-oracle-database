# 🔒 Security

Security best practices for the Oracle AI project.

## Secrets Management

- All secrets stored in `.env` — NEVER committed to git
- `.gitignore` excludes `.env` and sensitive files
- API keys rotated every 90 days
- Never expose credentials in logs or error messages

## .env File

```
DB_USER=appuser
DB_PASSWORD=Welcome1
DB_DSN=localhost:1521/pdb26
GROQ_API_KEY=your_key_here
HF_TOKEN=your_token_here
```

## SQL Injection Prevention

Always use parameterized queries:

```python
# WRONG - vulnerable to injection
cursor.execute(f"SELECT * FROM EMPLOYEES WHERE NAME = '{user_input}'")

# RIGHT - parameterized
cursor.execute("SELECT * FROM EMPLOYEES WHERE NAME = :1", [user_input])
```

## GCP Firewall Rules

```bash
# Oracle port - restricted
gcloud compute firewall-rules list --filter="name:allow-oracle"

# Only allow known IPs for Oracle
gcloud compute firewall-rules create allow-oracle \
  --allow tcp:1521 \
  --source-ranges YOUR_IP/32
```

## Oracle Triggers (Business Rules)

```sql
-- Prevents salary decreases
trg_prevent_salary_cut

-- Audits all changes
trg_salary_audit
trg_new_employee
```

## GitHub Security

- Never commit tokens or API keys
- Use GitHub Secrets for CI/CD
- Regenerate tokens if accidentally exposed
- Use short expiry tokens (90 days)

## Cloud Run Security

- Services use HTTPS only
- Environment variables for secrets
- No hardcoded credentials in code
- Principle of least privilege for DB user

## Oracle User Permissions

```sql
-- appuser has minimal permissions
GRANT SELECT, INSERT, UPDATE ON EMPLOYEES TO appuser;
GRANT SELECT ON DEPARTMENTS TO appuser;
-- No DROP, CREATE, or DBA privileges
```

## Security Checklist

- [ ] .env not committed to git
- [ ] Parameterized queries used everywhere
- [ ] GCP firewall rules configured
- [ ] Oracle user has minimal permissions
- [ ] API keys rotated regularly
- [ ] GitHub token has minimal scope
- [ ] HTTPS enabled on Cloud Run
