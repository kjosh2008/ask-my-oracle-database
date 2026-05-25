# 🗄️ Database Triggers

Oracle triggers that automatically fire when data changes — no application code needed!

## Overview

| Trigger | Event | Action |
|---------|-------|--------|
| `trg_salary_audit` | After SALARY UPDATE | Auto-logs to EMPLOYEE_AUDIT |
| `trg_salary_history` | After SALARY UPDATE | Auto-logs to SALARY_HISTORY |
| `trg_new_employee` | After INSERT | Auto-logs new hires |
| `trg_prevent_salary_cut` | Before UPDATE | Blocks salary decreases |
| `trg_employee_timestamp` | Before UPDATE | Auto-updates MODIFIED_BY |

## Create All Triggers

```bash
python3 create_triggers.py
```

## How They Work

### 1. Salary Audit Trigger
Fires automatically when any salary is updated:
```sql
-- Every salary change creates an audit record
UPDATE EMPLOYEES SET SALARY = 100000 WHERE EMPLOYEE_ID = 1;
-- Automatically inserts into EMPLOYEE_AUDIT
```

### 2. Prevent Salary Decrease
Blocks any attempt to lower a salary:
```sql
-- This will FAIL with ORA-20001
UPDATE EMPLOYEES SET SALARY = 1000 WHERE EMPLOYEE_ID = 1;
-- ERROR: Salary decrease not allowed!
```

### 3. New Employee Logging
Automatically logs every new hire:
```sql
INSERT INTO EMPLOYEES (FIRST_NAME, ...) VALUES ('John', ...);
-- Automatically creates NEW_HIRE record in EMPLOYEE_AUDIT
```

## View Audit Logs

```sql
SELECT * FROM EMPLOYEE_AUDIT ORDER BY CHANGED_DATE DESC;
SELECT * FROM SALARY_HISTORY ORDER BY CHANGE_DATE DESC;
```

## Check Trigger Status

```sql
SELECT TRIGGER_NAME, STATUS
FROM ALL_TRIGGERS
WHERE OWNER = 'APPUSER';
```
