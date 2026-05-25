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

## Setup

```bash
python3 create_triggers.py
```

## How Each Trigger Works

### 1. trg_salary_audit
Fires after every salary update:
```sql
UPDATE EMPLOYEES SET SALARY = 100000 WHERE EMPLOYEE_ID = 1;
-- Trigger fires! Inserts into EMPLOYEE_AUDIT automatically
```

### 2. trg_salary_history
Logs every salary change with old and new values:
```sql
SELECT * FROM SALARY_HISTORY ORDER BY CHANGE_DATE DESC;
```

### 3. trg_new_employee
Every new hire is automatically logged:
```sql
INSERT INTO EMPLOYEES (FIRST_NAME, ...) VALUES ('John', ...);
-- Trigger fires! Creates NEW_HIRE record in EMPLOYEE_AUDIT
```

### 4. trg_prevent_salary_cut
Blocks any salary decrease:
```sql
UPDATE EMPLOYEES SET SALARY = 1000 WHERE EMPLOYEE_ID = 1;
-- ERROR: ORA-20001: Salary decrease not allowed!
```

### 5. trg_employee_timestamp
Auto-updates MODIFIED_BY on every change:
```sql
UPDATE EMPLOYEES SET JOB_ID = 'AI_ENG' WHERE EMPLOYEE_ID = 1;
-- MODIFIED_BY automatically set to current user
```

## View Audit Logs

```sql
-- All salary changes
SELECT * FROM EMPLOYEE_AUDIT
WHERE ACTION = 'SALARY_UPDATE'
ORDER BY CHANGED_DATE DESC;

-- All new hires
SELECT * FROM EMPLOYEE_AUDIT
WHERE ACTION = 'NEW_HIRE'
ORDER BY CHANGED_DATE DESC;

-- Full salary history
SELECT * FROM SALARY_HISTORY
ORDER BY CHANGE_DATE DESC;
```

## Check Trigger Status

```sql
SELECT TRIGGER_NAME, TRIGGER_TYPE,
       TRIGGERING_EVENT, STATUS
FROM ALL_TRIGGERS
WHERE OWNER = 'APPUSER'
ORDER BY TRIGGER_NAME;
```

## Enable/Disable

```sql
ALTER TRIGGER trg_prevent_salary_cut DISABLE;
ALTER TRIGGER trg_prevent_salary_cut ENABLE;
ALTER TABLE EMPLOYEES DISABLE ALL TRIGGERS;
```

## Why Triggers Matter

| Without Triggers | With Triggers |
|-----------------|---------------|
| Manual audit logging | Automatic audit trail |
| App must enforce rules | Database enforces rules |
| Easy to bypass | Cannot be bypassed |
| Inconsistent logging | Always consistent |
