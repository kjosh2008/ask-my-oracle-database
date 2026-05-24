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

# ── 2. Read full schema from Oracle ───────────────────────────────────────
def get_full_schema():
    conn = get_connection()
    cursor = conn.cursor()

    # Get all tables
    cursor.execute("""
        SELECT table_name 
        FROM all_tables 
        WHERE owner = UPPER(:1)
        ORDER BY table_name
    """, [os.getenv("DB_USER")])
    tables = cursor.fetchall()

    schema = {}
    for (table,) in tables:
        # Get columns
        cursor.execute("""
            SELECT column_name, data_type, data_length, 
                   nullable, data_default
            FROM all_tab_columns
            WHERE owner = UPPER(:1)
            AND table_name = :2
            ORDER BY column_id
        """, [os.getenv("DB_USER"), table])
        columns = cursor.fetchall()

        # Get constraints
        cursor.execute("""
            SELECT constraint_type, constraint_name
            FROM all_constraints
            WHERE owner = UPPER(:1)
            AND table_name = :2
        """, [os.getenv("DB_USER"), table])
        constraints = cursor.fetchall()

        # Get row count
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        row_count = cursor.fetchone()[0]

        schema[table] = {
            "columns": [
                {
                    "name": col[0],
                    "type": col[1],
                    "length": col[2],
                    "nullable": col[3],
                    "default": col[4]
                } for col in columns
            ],
            "constraints": [
                {"type": c[0], "name": c[1]} for c in constraints
            ],
            "row_count": row_count
        }

    cursor.close()
    conn.close()
    return schema


# ── 3. AI generates documentation for each table ──────────────────────────
def document_table(table_name, table_info):
    prompt = f"""You are a senior Oracle DBA and technical writer.
    
Generate professional documentation for this Oracle database table.
Return ONLY a JSON object, no markdown, no backticks, raw JSON only:

Table Name: {table_name}
Columns: {json.dumps(table_info['columns'], indent=2)}
Constraints: {json.dumps(table_info['constraints'], indent=2)}
Row Count: {table_info['row_count']}

Return this exact structure:
{{
  "table_name": "{table_name}",
  "purpose": "What this table stores and its business purpose",
  "business_context": "How this table fits in the overall system",
  "columns": [
    {{
      "name": "column name",
      "description": "what this column stores",
      "business_meaning": "business significance"
    }}
  ],
  "relationships": "How this table relates to other tables",
  "usage_notes": "Important notes for developers and DBAs",
  "sample_queries": [
    "SELECT ... useful example query 1",
    "SELECT ... useful example query 2"
  ]
}}"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=1000
    )
    result = response.choices[0].message.content.strip()
    result = result.replace("```json", "").replace("```", "").strip()
    return json.loads(result)


# ── 4. Generate markdown documentation ────────────────────────────────────
def generate_markdown(docs, schema):
    md = f"""# 📊 Oracle Database Documentation
**Generated:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}  
**Database:** {os.getenv("DB_DSN")}  
**Schema Owner:** {os.getenv("DB_USER").upper()}  
**Total Tables:** {len(docs)}  

---

## 📋 Table of Contents
"""
    for table_name in docs:
        md += f"- [{table_name}](#{table_name.lower()})\n"

    md += "\n---\n"

    for table_name, doc in docs.items():
        row_count = schema[table_name]['row_count']
        md += f"""
## {table_name}
**Rows:** {row_count:,}

**Purpose:** {doc['purpose']}

**Business Context:** {doc['business_context']}

### Columns

| Column | Type | Nullable | Description | Business Meaning |
|--------|------|----------|-------------|-----------------|
"""
        for col_doc in doc['columns']:
            # Find column type from schema
            col_info = next(
                (c for c in schema[table_name]['columns'] 
                 if c['name'] == col_doc['name']), 
                {}
            )
            col_type = col_info.get('type', 'UNKNOWN')
            nullable = col_info.get('nullable', 'Y')
            md += f"| {col_doc['name']} | {col_type} | {'Yes' if nullable == 'Y' else 'No'} | {col_doc['description']} | {col_doc['business_meaning']} |\n"

        md += f"""
### Relationships
{doc['relationships']}

### Usage Notes
{doc['usage_notes']}

### Sample Queries
```sql
{chr(10).join(doc['sample_queries'])}
```

---
"""
    return md


# ── 5. Main ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("🔮 Oracle Schema Documentation Generator\n")

    print("📡 Connecting to Oracle...")
    schema = get_full_schema()
    print(f"✅ Found {len(schema)} tables: {', '.join(schema.keys())}\n")

    docs = {}
    for table_name, table_info in schema.items():
        print(f"📝 Documenting {table_name}...")
        try:
            docs[table_name] = document_table(table_name, table_info)
            print(f"✅ {table_name} documented!")
        except Exception as e:
            print(f"❌ Error documenting {table_name}: {e}")

    print("\n📄 Generating markdown file...")
    markdown = generate_markdown(docs, schema)

    output_file = "DATABASE_DOCUMENTATION.md"
    with open(output_file, "w") as f:
        f.write(markdown)

    print(f"✅ Documentation saved to: {output_file}")
    print(f"\n🎉 Done! Open {output_file} to see your documentation.")