# 🔴 Oracle Integration

## Infrastructure

| Setting | Value |
|---------|-------|
| VM Name | oracle-26ai-prod |
| Zone | northamerica-northeast1-a |
| Machine Type | n2-standard-16 |
| Static IP | 34.19.157.215 |
| Port | 1521 |
| Service | pdb26 |
| User | appuser |
| Version | Oracle 23ai |

## Local Connection (SSH Tunnel)

```bash
# Start SSH tunnel
gcloud compute ssh oracle-26ai-prod \
  --zone=northamerica-northeast1-a \
  -- -L 1521:localhost:1521 -N

# DSN for local
DB_DSN=localhost:1521/pdb26
```

## Cloud Run Connection (Direct)

```bash
# DSN for Cloud Run
DB_DSN=34.19.157.215:1521/pdb26
```

## Python Connection

```python
import oracledb
import os

conn = oracledb.connect(
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    dsn=os.getenv("DB_DSN")
)
cursor = conn.cursor()
cursor.execute("SELECT * FROM EMPLOYEES")
rows = cursor.fetchall()
cursor.close()
conn.close()
```

## Database Schema

| Table | Records | Description |
|-------|---------|-------------|
| EMPLOYEES | 12 | Employee profiles |
| DEPARTMENTS | 6 | Department data |
| JOBS | 12 | Job titles with salary bands |
| PROJECTS | 5 | Enterprise projects |
| PERFORMANCE_REVIEWS | 10 | Employee ratings |
| SALARY_HISTORY | Auto | Salary change log |
| EMPLOYEE_AUDIT | Auto | Audit trail |
| EMPLOYEE_PROJECTS | - | Project assignments |

## Oracle SQL Syntax

```sql
-- Pagination
SELECT * FROM EMPLOYEES FETCH FIRST 5 ROWS ONLY;

-- Null handling
SELECT NVL(SALARY, 0) FROM EMPLOYEES;

-- Current date
SELECT SYSDATE FROM DUAL;

-- String functions
SELECT UPPER(FIRST_NAME) FROM EMPLOYEES;

-- Join example
SELECT E.FIRST_NAME, D.DEPT_NAME
FROM EMPLOYEES E
JOIN DEPARTMENTS D ON E.DEPT_ID = D.DEPT_ID;
```

## DR Setup

| Setting | Value |
|---------|-------|
| VM Name | oracle-26ai-dr |
| Zone | northamerica-northeast1-a |
| Static IP | 34.152.34.31 |

## Cost Saving

```bash
# Stop VMs when not in use
gcloud compute instances stop oracle-26ai-prod \
  --zone=northamerica-northeast1-a
gcloud compute instances stop oracle-26ai-dr \
  --zone=northamerica-northeast1-a
```
