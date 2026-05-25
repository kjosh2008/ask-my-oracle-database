# 🔧 Troubleshooting

Common errors and fixes.

## Oracle Connection Issues

### Error: Connection refused
```
oracledb.exceptions.OperationalError: DPY-6005: cannot connect
[Errno 61] Connection refused
```
**Fix:** Start SSH tunnel:
```bash
gcloud compute ssh oracle-26ai-prod \
  --zone=northamerica-northeast1-a \
  -- -L 1521:localhost:1521 -N
```

### Error: Connection timed out (Cloud Run)
```
DPY-6005: timed out
```
**Fix:** Check Oracle VM IP:
```bash
gcloud compute instances list
# Update Cloud Run env var if IP changed
gcloud run services update ask-my-database \
  --set-env-vars DB_DSN=NEW_IP:1521/pdb26
```

### Error: ORA-01017 Invalid credentials
**Fix:** Check DB_USER and DB_PASSWORD in `.env`

## Python Issues

### Error: ModuleNotFoundError
```
ModuleNotFoundError: No module named 'oracledb'
```
**Fix:** Activate venv:
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Error: python-dotenv parse error
```
python-dotenv could not parse statement starting at line 6
```
**Fix:** Check `.env` file for invalid lines:
```bash
cat .env
# Remove any lines that look like shell commands
```

## Oracle SQL Errors

### ORA-00904: Invalid identifier
Column name is wrong. Oracle uses UPPERCASE:
```sql
-- Wrong
SELECT salary FROM employees

-- Correct
SELECT SALARY FROM EMPLOYEES
```

### ORA-01791: Not a SELECTed expression
Can't ORDER BY a column not in SELECT:
```sql
-- Wrong
SELECT DISTINCT EMPLOYEE_ID FROM EMPLOYEES ORDER BY SALARY

-- Correct
SELECT DISTINCT EMPLOYEE_ID, SALARY FROM EMPLOYEES ORDER BY SALARY
```

### ORA-20001: Salary decrease not allowed
The trigger blocked a salary decrease — this is working correctly!

## Cloud Run Issues

### 404 Not Found
Wrong Dockerfile used. Check which app is deployed:
```bash
gcloud run services describe ask-my-database \
  --region northamerica-northeast1
```

### 500 Internal Server Error
Check Cloud Run logs:
```bash
gcloud run services logs read ask-my-database \
  --region northamerica-northeast1
```

## GitHub Issues

### Push rejected
```
! [rejected] main -> main (fetch first)
```
**Fix:** Force push:
```bash
git push --force https://TOKEN@github.com/kjosh2008/ask-my-oracle-database.git main
```

### Workflow permission error
```
refusing to allow a Personal Access Token to create workflow
```
**Fix:** Add `workflow` scope to GitHub token.

## GCP Issues

### VM not starting
```bash
gcloud compute instances start oracle-26ai-prod \
  --zone=northamerica-northeast1-a
```

### Static IP lost after restart
IP should be permanent since we reserved it:
```bash
gcloud compute addresses describe oracle-prod-ip \
  --region northamerica-northeast1
```
