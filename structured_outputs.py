from groq import Groq
import os
import json
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def ask(prompt):
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=500
    )
    return response.choices[0].message.content.strip()


# ── Example 1: Basic JSON Output ───────────────────────────────────────────
print("\n" + "="*50)
print("📝 Example 1: Basic JSON Output")
print("="*50)

prompt = """Analyze this Oracle SQL query and return ONLY a JSON object.
No markdown, no backticks, no explanation — raw JSON only.

Query: SELECT * FROM EMPLOYEES WHERE SALARY > 50000

Return this exact structure:
{
  "is_optimized": true or false,
  "issues": ["issue1", "issue2"],
  "suggestion": "improved query here",
  "performance_impact": "low/medium/high"
}"""

result = ask(prompt)
print("Raw response:")
print(result)

# Parse the JSON
try:
    data = json.loads(result)
    print("\n✅ Successfully parsed JSON!")
    print(f"Is optimized: {data['is_optimized']}")
    print(f"Issues found: {data['issues']}")
    print(f"Suggestion: {data['suggestion']}")
    print(f"Performance impact: {data['performance_impact']}")
except json.JSONDecodeError as e:
    print(f"❌ JSON parse error: {e}")


# ── Example 2: Schema Documentation Generator ─────────────────────────────
print("\n" + "="*50)
print("📝 Example 2: Schema Documentation Generator")
print("="*50)

schema = """
Table: EMPLOYEES
Columns: EMPLOYEE_ID (NUMBER), FIRST_NAME (VARCHAR2), 
         LAST_NAME (VARCHAR2), EMAIL (VARCHAR2), 
         HIRE_DATE (DATE), SALARY (NUMBER)

Table: EMPLOYEE_AUDIT
Columns: AUDIT_ID (NUMBER), EMPLOYEE_ID (NUMBER), 
         ACTION (VARCHAR2), OLD_SALARY (NUMBER), 
         NEW_SALARY (NUMBER), CHANGED_BY (VARCHAR2), 
         CHANGED_DATE (DATE)
"""

prompt2 = f"""You are a database documentation expert.
Analyze this Oracle database schema and return ONLY a JSON object.
No markdown, no backticks, raw JSON only.

Schema:
{schema}

Return this exact structure:
{{
  "tables": [
    {{
      "name": "table name",
      "purpose": "what this table stores in one sentence",
      "primary_key": "column name",
      "important_columns": ["col1", "col2"],
      "relationships": "how it relates to other tables"
    }}
  ],
  "summary": "overall database purpose in one sentence"
}}"""

result2 = ask(prompt2)
print("Raw response:")
print(result2)

try:
    data2 = json.loads(result2)
    print("\n✅ Successfully parsed JSON!")
    print(f"\nDatabase Summary: {data2['summary']}")
    for table in data2['tables']:
        print(f"\nTable: {table['name']}")
        print(f"  Purpose: {table['purpose']}")
        print(f"  Primary Key: {table['primary_key']}")
except json.JSONDecodeError as e:
    print(f"❌ JSON parse error: {e}")


# ── Example 3: Query Optimizer ─────────────────────────────────────────────
print("\n" + "="*50)
print("📝 Example 3: Query Optimizer")
print("="*50)

bad_query = "SELECT * FROM EMPLOYEES, EMPLOYEE_AUDIT WHERE EMPLOYEES.EMPLOYEE_ID = EMPLOYEE_AUDIT.EMPLOYEE_ID"

prompt3 = f"""You are a senior Oracle DBA. Optimize this SQL query.
Return ONLY a JSON object, no markdown, no backticks, raw JSON only.

Query to optimize:
{bad_query}

Return this exact structure:
{{
  "original_query": "the original query",
  "optimized_query": "the optimized version",
  "changes_made": ["change1", "change2"],
  "estimated_improvement": "percentage or description",
  "explanation": "why these changes help"
}}"""

result3 = ask(prompt3)
print("Raw response:")
print(result3)

try:
    data3 = json.loads(result3)
    print("\n✅ Successfully parsed JSON!")
    print(f"\nOptimized Query:\n{data3['optimized_query']}")
    print(f"\nChanges Made:")
    for change in data3['changes_made']:
        print(f"  - {change}")
    print(f"\nEstimated Improvement: {data3['estimated_improvement']}")
except json.JSONDecodeError as e:
    print(f"❌ JSON parse error: {e}")