from groq import Groq
import os
import json
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# ── 1. Schema context (so AI knows your tables) ────────────────────────────
SCHEMA = """
Oracle Database Schema:

Table: EMPLOYEES
Columns: EMPLOYEE_ID (NUMBER, PRIMARY KEY), FIRST_NAME (VARCHAR2), 
         LAST_NAME (VARCHAR2), EMAIL (VARCHAR2), 
         HIRE_DATE (DATE), SALARY (NUMBER)

Table: EMPLOYEE_AUDIT
Columns: AUDIT_ID (NUMBER, PRIMARY KEY), EMPLOYEE_ID (NUMBER, FOREIGN KEY), 
         ACTION (VARCHAR2), OLD_SALARY (NUMBER), 
         NEW_SALARY (NUMBER), CHANGED_BY (VARCHAR2), CHANGED_DATE (DATE)
"""

# ── 2. Query Optimizer function ────────────────────────────────────────────
def optimize_query(sql):
    prompt = f"""You are a senior Oracle DBA with 20 years of experience.
    
Database Schema:
{SCHEMA}

Analyze and optimize this Oracle SQL query:
{sql}

Return ONLY a JSON object, no markdown, no backticks, raw JSON only:
{{
  "original_query": "the original query",
  "optimized_query": "the fully optimized Oracle SQL query",
  "issues_found": [
    {{"issue": "description", "severity": "high/medium/low"}}
  ],
  "optimizations_applied": ["optimization1", "optimization2"],
  "index_recommendations": ["CREATE INDEX..."],
  "estimated_improvement": "description of performance gain",
  "explanation": "detailed explanation of all changes"
}}"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=1000
    )
    result = response.choices[0].message.content.strip()
    
    # Clean up in case model adds backticks
    result = result.replace("```json", "").replace("```", "").strip()
    return json.loads(result)


# ── 3. Pretty print results ────────────────────────────────────────────────
def print_optimization(data):
    print("\n" + "="*60)
    print("📝 ORIGINAL QUERY:")
    print(f"   {data['original_query']}")
    
    print("\n✅ OPTIMIZED QUERY:")
    print(f"   {data['optimized_query']}")
    
    print("\n🚨 ISSUES FOUND:")
    for issue in data['issues_found']:
        severity_icon = "🔴" if issue['severity'] == 'high' else "🟡" if issue['severity'] == 'medium' else "🟢"
        print(f"   {severity_icon} [{issue['severity'].upper()}] {issue['issue']}")
    
    print("\n🔧 OPTIMIZATIONS APPLIED:")
    for opt in data['optimizations_applied']:
        print(f"   • {opt}")
    
    print("\n📈 INDEX RECOMMENDATIONS:")
    for idx in data['index_recommendations']:
        print(f"   • {idx}")
    
    print(f"\n⚡ ESTIMATED IMPROVEMENT:")
    print(f"   {data['estimated_improvement']}")
    
    print(f"\n💡 EXPLANATION:")
    print(f"   {data['explanation']}")
    print("="*60)


# ── 4. Test with bad queries ───────────────────────────────────────────────
bad_queries = [
    # Bad query 1: SELECT * with no filter
    "SELECT * FROM EMPLOYEES",
    
    # Bad query 2: Old style join
    "SELECT * FROM EMPLOYEES, EMPLOYEE_AUDIT WHERE EMPLOYEES.EMPLOYEE_ID = EMPLOYEE_AUDIT.EMPLOYEE_ID",
    
    # Bad query 3: Function on indexed column (prevents index use)
    "SELECT * FROM EMPLOYEES WHERE UPPER(FIRST_NAME) = 'JANE'",
]

if __name__ == "__main__":
    print("🔮 Oracle Query Optimizer powered by AI\n")
    
    for i, query in enumerate(bad_queries, 1):
        print(f"\n{'='*60}")
        print(f"🔍 Analyzing Query {i} of {len(bad_queries)}...")
        try:
            result = optimize_query(query)
            print_optimization(result)
        except Exception as e:
            print(f"❌ Error: {e}")
    
    # Interactive mode
    print("\n\n🤖 Interactive Mode — paste your own queries!")
    print("Type 'quit' to exit\n")
    
    while True:
        print("-"*60)
        query = input("Paste your SQL query: ").strip()
        if query.lower() == 'quit':
            break
        if query:
            try:
                result = optimize_query(query)
                print_optimization(result)
            except Exception as e:
                print(f"❌ Error parsing response: {e}")