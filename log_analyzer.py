from groq import Groq
import oracledb
import os
import json
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# ── 1. Connect to Oracle ───────────────────────────────────────────────────
def get_connection():
    return oracledb.connect(
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        dsn=os.getenv("DB_DSN")
    )


# ── 2. Fetch audit logs from Oracle ───────────────────────────────────────
def get_audit_logs():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            AUDIT_ID,
            EMPLOYEE_ID,
            ACTION,
            OLD_SALARY,
            NEW_SALARY,
            CHANGED_BY,
            CHANGED_DATE
        FROM EMPLOYEE_AUDIT
        ORDER BY CHANGED_DATE DESC
    """)

    rows = cursor.fetchall()
    cursor.close()
    conn.close()

    logs = []
    for row in rows:
        logs.append({
            "audit_id": row[0],
            "employee_id": row[1],
            "action": row[2],
            "old_salary": float(row[3]) if row[3] else None,
            "new_salary": float(row[4]) if row[4] else None,
            "changed_by": row[5],
            "changed_date": str(row[6])
        })
    return logs


# ── 3. Get employee details ────────────────────────────────────────────────
def get_employees():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT EMPLOYEE_ID, FIRST_NAME, LAST_NAME, SALARY
        FROM EMPLOYEES
    """)

    rows = cursor.fetchall()
    cursor.close()
    conn.close()

    return {
        row[0]: {
            "first_name": row[1],
            "last_name": row[2],
            "current_salary": float(row[3]) if row[3] else None
        } for row in rows
    }


# ── 4. AI analyzes logs for anomalies ─────────────────────────────────────
def analyze_logs(logs, employees):
    prompt = f"""You are a senior Oracle DBA and security expert.
Analyze these audit logs for suspicious or anomalous activity.

Employee Data:
{json.dumps(employees, indent=2)}

Audit Logs:
{json.dumps(logs, indent=2)}

Look for these anomalies:
1. Unusually large salary increases (over 20%)
2. Multiple changes in a short time period
3. Changes made by unauthorized users
4. Suspicious patterns or timing
5. Any other red flags

Return ONLY a JSON object, no markdown, no backticks, raw JSON only:
{{
  "risk_level": "low/medium/high/critical",
  "total_events_analyzed": 0,
  "anomalies_found": [
    {{
      "type": "anomaly type",
      "severity": "low/medium/high/critical",
      "description": "what happened",
      "affected_employee": "name or ID",
      "recommendation": "what to do about it"
    }}
  ],
  "normal_events": 0,
  "suspicious_events": 0,
  "summary": "overall security assessment in 2-3 sentences",
  "immediate_actions": ["action1", "action2"]
}}"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=1000
    )
    result = response.choices[0].message.content.strip()
    result = result.replace("```json", "").replace("```", "").strip()
    return json.loads(result)


# ── 5. Pretty print security report ───────────────────────────────────────
def print_security_report(analysis, logs):
    risk_icons = {
        "low": "🟢",
        "medium": "🟡",
        "high": "🔴",
        "critical": "🚨"
    }

    risk = analysis['risk_level']
    icon = risk_icons.get(risk, "⚪")

    print("\n" + "="*60)
    print("🔐 ORACLE SECURITY AUDIT REPORT")
    print(f"📅 Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60)

    print(f"\n{icon} OVERALL RISK LEVEL: {risk.upper()}")
    print(f"\n📊 STATISTICS:")
    print(f"   Total Events Analyzed: {analysis['total_events_analyzed']}")
    print(f"   Normal Events: {analysis['normal_events']}")
    print(f"   Suspicious Events: {analysis['suspicious_events']}")

    print(f"\n📋 SUMMARY:")
    print(f"   {analysis['summary']}")

    if analysis['anomalies_found']:
        print(f"\n🚨 ANOMALIES DETECTED ({len(analysis['anomalies_found'])}):")
        for anomaly in analysis['anomalies_found']:
            sev_icon = risk_icons.get(anomaly['severity'], "⚪")
            print(f"\n   {sev_icon} [{anomaly['severity'].upper()}] {anomaly['type']}")
            print(f"   👤 Affected: {anomaly['affected_employee']}")
            print(f"   📝 Description: {anomaly['description']}")
            print(f"   💡 Recommendation: {anomaly['recommendation']}")
    else:
        print("\n✅ NO ANOMALIES DETECTED")

    if analysis['immediate_actions']:
        print(f"\n⚡ IMMEDIATE ACTIONS REQUIRED:")
        for action in analysis['immediate_actions']:
            print(f"   • {action}")

    print("\n" + "="*60)

    # Save report to file
    report_file = f"security_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(report_file, "w") as f:
        json.dump({
            "generated_at": datetime.now().isoformat(),
            "analysis": analysis,
            "raw_logs": logs
        }, f, indent=2)
    print(f"💾 Full report saved to: {report_file}")


# ── 6. Main ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("🔐 Oracle Log Analyzer & Anomaly Detector")
    print("Powered by AI + Oracle 23ai\n")

    print("📡 Connecting to Oracle...")
    try:
        logs = get_audit_logs()
        employees = get_employees()
        print(f"✅ Fetched {len(logs)} audit log entries")
        print(f"✅ Fetched {len(employees)} employee records")
    except Exception as e:
        print(f"❌ Error: {e}")
        exit()

    print("\n🤖 AI is analyzing logs for anomalies...")
    try:
        analysis = analyze_logs(logs, employees)
        print_security_report(analysis, logs)
    except Exception as e:
        print(f"❌ Error analyzing logs: {e}")