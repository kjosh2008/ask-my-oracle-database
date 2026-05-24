import oracledb
import os
from dotenv import load_dotenv

load_dotenv()

conn = oracledb.connect(
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    dsn=os.getenv("DB_DSN")
)
cursor = conn.cursor()
print("🔌 Connected to Oracle 23ai!\n")

def create_trigger(name, sql, description):
    try:
        cursor.execute(f"DROP TRIGGER {name}")
    except:
        pass
    try:
        cursor.execute(sql)
        conn.commit()
        print(f"✅ {description}")
    except Exception as e:
        print(f"❌ {description}: {e}")

# ── Trigger 1: Salary Audit Log ────────────────────────────────────────────
create_trigger("trg_salary_audit", """
CREATE OR REPLACE TRIGGER trg_salary_audit
AFTER UPDATE OF SALARY ON EMPLOYEES
FOR EACH ROW
WHEN (OLD.SALARY != NEW.SALARY OR OLD.SALARY IS NULL)
BEGIN
    INSERT INTO EMPLOYEE_AUDIT (
        EMPLOYEE_ID, ACTION, OLD_SALARY, NEW_SALARY,
        CHANGED_BY, CHANGED_DATE
    ) VALUES (
        :NEW.EMPLOYEE_ID,
        'SALARY_UPDATE',
        :OLD.SALARY,
        :NEW.SALARY,
        SYS_CONTEXT('USERENV', 'SESSION_USER'),
        SYSDATE
    );
END;
""", "Trigger 1: trg_salary_audit (logs salary changes to EMPLOYEE_AUDIT)")

# ── Trigger 2: Salary History ──────────────────────────────────────────────
create_trigger("trg_salary_history", """
CREATE OR REPLACE TRIGGER trg_salary_history
AFTER UPDATE OF SALARY ON EMPLOYEES
FOR EACH ROW
WHEN (OLD.SALARY != NEW.SALARY OR OLD.SALARY IS NULL)
BEGIN
    INSERT INTO SALARY_HISTORY (
        EMPLOYEE_ID, OLD_SALARY, NEW_SALARY,
        CHANGE_DATE, CHANGE_REASON, CHANGED_BY
    ) VALUES (
        :NEW.EMPLOYEE_ID,
        :OLD.SALARY,
        :NEW.SALARY,
        SYSDATE,
        'Automatic salary update',
        SYS_CONTEXT('USERENV', 'SESSION_USER')
    );
END;
""", "Trigger 2: trg_salary_history (logs to SALARY_HISTORY)")

# ── Trigger 3: New Employee Welcome ───────────────────────────────────────
create_trigger("trg_new_employee", """
CREATE OR REPLACE TRIGGER trg_new_employee
AFTER INSERT ON EMPLOYEES
FOR EACH ROW
BEGIN
    INSERT INTO EMPLOYEE_AUDIT (
        EMPLOYEE_ID, ACTION, OLD_SALARY, NEW_SALARY,
        CHANGED_BY, CHANGED_DATE
    ) VALUES (
        :NEW.EMPLOYEE_ID,
        'NEW_HIRE',
        NULL,
        :NEW.SALARY,
        SYS_CONTEXT('USERENV', 'SESSION_USER'),
        SYSDATE
    );
END;
""", "Trigger 3: trg_new_employee (logs new hires to EMPLOYEE_AUDIT)")

# ── Trigger 4: Prevent Salary Decrease ────────────────────────────────────
create_trigger("trg_prevent_salary_cut", """
CREATE OR REPLACE TRIGGER trg_prevent_salary_cut
BEFORE UPDATE OF SALARY ON EMPLOYEES
FOR EACH ROW
WHEN (NEW.SALARY < OLD.SALARY)
BEGIN
    RAISE_APPLICATION_ERROR(
        -20001,
        'ERROR: Salary decrease not allowed! ' ||
        'Current: $' || TO_CHAR(:OLD.SALARY, '999,999') ||
        ' Attempted: $' || TO_CHAR(:NEW.SALARY, '999,999')
    );
END;
""", "Trigger 4: trg_prevent_salary_cut (blocks salary decreases)")

# ── Trigger 5: Auto-update MODIFIED_BY ────────────────────────────────────
create_trigger("trg_employee_timestamp", """
CREATE OR REPLACE TRIGGER trg_employee_timestamp
BEFORE UPDATE ON EMPLOYEES
FOR EACH ROW
BEGIN
    :NEW.MODIFIED_BY := SYS_CONTEXT('USERENV', 'SESSION_USER');
END;
""", "Trigger 5: trg_employee_timestamp (auto-updates MODIFIED_BY)")

# ── Test the triggers ──────────────────────────────────────────────────────
print("\n🧪 Testing triggers...\n")

# Test 1: Update salary
print("Test 1: Updating salary (audit + history triggers)...")
try:
    cursor.execute("""
        UPDATE EMPLOYEES
        SET SALARY = SALARY + 1000
        WHERE FIRST_NAME = 'Jane' AND LAST_NAME = 'Smith'
    """)
    conn.commit()
    print("✅ Salary updated!")

    cursor.execute("""
        SELECT ACTION, OLD_SALARY, NEW_SALARY, CHANGED_DATE
        FROM EMPLOYEE_AUDIT
        WHERE ACTION = 'SALARY_UPDATE'
        ORDER BY CHANGED_DATE DESC
        FETCH FIRST 1 ROW ONLY
    """)
    row = cursor.fetchone()
    if row:
        print(f"✅ Audit log: {row[0]} | ${row[1]} -> ${row[2]} | {str(row[3])[:10]}")
except Exception as e:
    print(f"❌ Error: {e}")

# Test 2: Try to decrease salary
print("\nTest 2: Trying to DECREASE salary (should be blocked)...")
try:
    cursor.execute("""
        UPDATE EMPLOYEES SET SALARY = 1000
        WHERE FIRST_NAME = 'Jane' AND LAST_NAME = 'Smith'
    """)
    print("❌ Salary decrease was NOT blocked!")
except Exception as e:
    if "ORA-20001" in str(e):
        print("✅ Salary decrease correctly BLOCKED by trigger!")
    else:
        print(f"Error: {e}")

# Test 3: Insert new employee
print("\nTest 3: Adding new employee (new hire trigger)...")
try:
    cursor.execute("""
        INSERT INTO EMPLOYEES
        (FIRST_NAME, LAST_NAME, EMAIL, JOB_ID, SALARY, DEPT_ID, STATUS)
        VALUES ('Test', 'Employee', 'test.trigger@company.com',
                'IT_PROG', 70000, 1, 'ACTIVE')
    """)
    conn.commit()

    cursor.execute("""
        SELECT ACTION, NEW_SALARY, CHANGED_DATE
        FROM EMPLOYEE_AUDIT
        WHERE ACTION = 'NEW_HIRE'
        ORDER BY CHANGED_DATE DESC
        FETCH FIRST 1 ROW ONLY
    """)
    row = cursor.fetchone()
    if row:
        print(f"✅ New hire logged: {row[0]} | ${row[1]} | {str(row[2])[:10]}")

    cursor.execute("DELETE FROM EMPLOYEES WHERE EMAIL = 'test.trigger@company.com'")
    conn.commit()
    print("✅ Test employee cleaned up")
except Exception as e:
    print(f"Error: {e}")

# ── Show all triggers ──────────────────────────────────────────────────────
print("\n📋 All active triggers:")
cursor.execute("""
    SELECT TRIGGER_NAME, TRIGGER_TYPE, TRIGGERING_EVENT, STATUS
    FROM ALL_TRIGGERS
    WHERE OWNER = UPPER(:1)
    ORDER BY TRIGGER_NAME
""", [os.getenv("DB_USER")])
for t in cursor.fetchall():
    print(f"   {'✅' if t[3]=='ENABLED' else '❌'} {t[0]} | {t[1]} | {t[2]}")

cursor.close()
conn.close()
print("\n🎉 All triggers created and tested!")