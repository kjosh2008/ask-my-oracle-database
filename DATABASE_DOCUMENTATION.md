# 📊 Oracle Database Documentation
**Generated:** 2026-05-24 11:48:13  
**Database:** localhost:1521/pdb26  
**Schema Owner:** APPUSER  
**Total Tables:** 2  

---

## 📋 Table of Contents
- [EMPLOYEES](#employees)
- [EMPLOYEE_AUDIT](#employee_audit)

---

## EMPLOYEES
**Rows:** 3

**Purpose:** This table stores information about the employees of an organization, including personal details and employment history.

**Business Context:** This table is part of the human resources or payroll system, and is used to manage employee data, track employment history, and support business processes such as salary payments, benefits administration, and performance management.

### Columns

| Column | Type | Nullable | Description | Business Meaning |
|--------|------|----------|-------------|-----------------|
| EMPLOYEE_ID | NUMBER | No | Unique identifier for the employee | This is the primary key for the table and is used to identify each employee uniquely. |
| FIRST_NAME | VARCHAR2 | Yes | Employee's first name | This column stores the first name of the employee, and is used for personalization and communication purposes. |
| LAST_NAME | VARCHAR2 | Yes | Employee's last name | This column stores the last name of the employee, and is used for personalization and communication purposes. |
| EMAIL | VARCHAR2 | Yes | Employee's email address | This column stores the email address of the employee, and is used for communication and collaboration purposes. |
| HIRE_DATE | DATE | Yes | Date the employee was hired | This column stores the date the employee was hired, and is used to track employment history and calculate tenure. |
| SALARY | NUMBER | Yes | Employee's current salary | This column stores the current salary of the employee, and is used to support payroll processing and financial planning. |
| LAST_UPDATED | DATE | Yes | Date the employee record was last updated | This column stores the date the employee record was last updated, and is used for auditing and change tracking purposes. |
| CREATED_DATE | DATE | Yes | Date the employee record was created | This column stores the date the employee record was created, and is used for auditing and system tracking purposes. |
| MODIFIED_BY | VARCHAR2 | Yes | User who last modified the employee record | This column stores the user who last modified the employee record, and is used for auditing and security purposes. |

### Relationships
This table may be related to other tables such as DEPARTMENTS, JOB_HISTORY, and PERFORMANCE_REVIEWS, which store additional information about the employee's role, work history, and performance.

### Usage Notes
When querying this table, developers should be mindful of data sensitivity and ensure that proper security measures are in place to protect employee personal data. Additionally, when updating employee records, it is essential to follow proper change management procedures to maintain data integrity.

### Sample Queries
```sql
SELECT * FROM EMPLOYEES WHERE HIRE_DATE > SYSDATE - INTERVAL '1' YEAR
SELECT FIRST_NAME, LAST_NAME, SALARY FROM EMPLOYEES WHERE DEPARTMENT = 'SALES'
```

---

## EMPLOYEE_AUDIT
**Rows:** 3

**Purpose:** This table stores audit records of changes made to employee data, including salary updates and other modifications.

**Business Context:** The EMPLOYEE_AUDIT table is part of the human resources management system, providing a historical record of all changes made to employee information.

### Columns

| Column | Type | Nullable | Description | Business Meaning |
|--------|------|----------|-------------|-----------------|
| AUDIT_ID | NUMBER | No | A unique identifier for each audit record | Used to track and identify specific changes made to employee data |
| EMPLOYEE_ID | NUMBER | Yes | The identifier of the employee whose data was modified | References the employee's record in the main employee table |
| ACTION | VARCHAR2 | Yes | The type of action performed (e.g. salary update, data correction) | Describes the nature of the change made to the employee's data |
| OLD_SALARY | NUMBER | Yes | The employee's salary before the change was made | Used to track changes to employee compensation |
| NEW_SALARY | NUMBER | Yes | The employee's salary after the change was made | Used to track changes to employee compensation |
| CHANGED_BY | VARCHAR2 | Yes | The user who made the change to the employee's data | Used for auditing and tracking purposes |
| CHANGED_DATE | DATE | Yes | The date and time the change was made | Used to track when changes were made to the employee's data |

### Relationships
The EMPLOYEE_AUDIT table is related to the main employee table through the EMPLOYEE_ID column. It may also be related to other tables, such as user authentication tables, through the CHANGED_BY column.

### Usage Notes
The EMPLOYEE_AUDIT table is used to track changes to employee data over time. It is essential to maintain the integrity of this table to ensure accurate auditing and reporting. Developers and DBAs should be aware of the relationships between this table and other tables in the system to ensure proper data consistency and referential integrity.

### Sample Queries
```sql
SELECT * FROM EMPLOYEE_AUDIT WHERE EMPLOYEE_ID = 123 ORDER BY CHANGED_DATE DESC
SELECT COUNT(*) FROM EMPLOYEE_AUDIT WHERE ACTION = 'SALARY UPDATE' AND CHANGED_DATE > SYSDATE - 30
```

---
