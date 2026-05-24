from groq import Groq
import os
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def ask(prompt, label=""):
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=500
    )
    result = response.choices[0].message.content.strip()
    print(f"\n{'='*50}")
    print(f"📝 {label}")
    print(f"{'='*50}")
    print(result)
    return result

# ── Test 1: Vague vs Specific ──────────────────────────────────────────────
ask("Tell me about employees", "❌ VAGUE PROMPT")
ask("List the top 3 highest paid employees with their full names and salaries from an Oracle table called EMPLOYEES", "✅ SPECIFIC PROMPT")

# ── Test 2: Assigning a Role ───────────────────────────────────────────────
ask("Is this SQL good? SELECT * FROM EMPLOYEES", "❌ NO ROLE")
ask("You are a senior Oracle DBA with 20 years experience. Review this SQL and suggest optimizations: SELECT * FROM EMPLOYEES", "✅ WITH ROLE")

# ── Test 3: Specifying Output Format ──────────────────────────────────────
ask("Write a SQL query to find the highest salary", "❌ NO FORMAT")
ask("""Write a SQL query to find the highest salary.
Return ONLY a JSON object with these exact fields:
{
  "sql": "the query here",
  "explanation": "what it does in one sentence",
  "complexity": "simple/medium/complex"
}
No other text.""", "✅ WITH FORMAT")