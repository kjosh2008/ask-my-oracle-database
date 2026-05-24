import os
from dotenv import load_dotenv
from datasets import Dataset
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    TrainingArguments,
)
from peft import LoraConfig, get_peft_model
from trl import SFTTrainer
from huggingface_hub import login

load_dotenv()

# ── 1. Login to Hugging Face ───────────────────────────────────────────────
print("🔑 Logging into Hugging Face...")
login(token=os.getenv("HF_TOKEN"))
print("✅ Logged in!\n")

# ── 2. Training Data — Oracle DBA Q&A pairs ────────────────────────────────
print("📚 Preparing training data...")

TRAINING_DATA = [
    {
        "instruction": "How do I recover a dropped table in Oracle?",
        "response": """To recover a dropped table in Oracle, use Flashback:
1. Check recycle bin: SELECT * FROM RECYCLEBIN;
2. Recover table: FLASHBACK TABLE employees TO BEFORE DROP;
Note: This only works if the table was NOT dropped with PURGE option."""
    },
    {
        "instruction": "How do I create an index in Oracle 23ai?",
        "response": """To create an index in Oracle 23ai:
Basic index: CREATE INDEX idx_salary ON employees(salary);
Unique index: CREATE UNIQUE INDEX idx_email ON employees(email);
Composite index: CREATE INDEX idx_name ON employees(last_name, first_name);
Function-based: CREATE INDEX idx_upper_name ON employees(UPPER(last_name));
Always create indexes on columns used in WHERE clauses."""
    },
    {
        "instruction": "What is the difference between DELETE and TRUNCATE in Oracle?",
        "response": """DELETE vs TRUNCATE in Oracle:
DELETE:
- Removes specific rows (can use WHERE clause)
- Can be rolled back (generates undo)
- Triggers fire
- Slower for large tables
- Example: DELETE FROM employees WHERE dept_id = 5;

TRUNCATE:
- Removes ALL rows
- Cannot be rolled back (DDL operation)
- Triggers do NOT fire
- Much faster for large tables
- Example: TRUNCATE TABLE temp_employees;

Use DELETE when you need to remove specific rows or need rollback capability.
Use TRUNCATE when you need to remove all rows quickly."""
    },
    {
        "instruction": "How do I check tablespace usage in Oracle?",
        "response": """To check tablespace usage in Oracle:
SELECT 
    tablespace_name,
    ROUND(used_space * 8192 / 1024 / 1024, 2) AS used_mb,
    ROUND(tablespace_size * 8192 / 1024 / 1024, 2) AS total_mb,
    ROUND((used_space / tablespace_size) * 100, 2) AS pct_used
FROM dba_tablespace_usage_metrics
ORDER BY pct_used DESC;

Alert when tablespace is over 80% full.
Add datafiles if needed: ALTER TABLESPACE users ADD DATAFILE SIZE 1G;"""
    },
    {
        "instruction": "How do I find long running queries in Oracle?",
        "response": """To find long running queries in Oracle:
SELECT 
    s.sid,
    s.serial#,
    s.username,
    s.status,
    q.sql_text,
    ROUND(q.elapsed_time/1000000, 2) AS elapsed_seconds
FROM v$session s
JOIN v$sql q ON s.sql_id = q.sql_id
WHERE q.elapsed_time > 60000000  -- over 60 seconds
ORDER BY q.elapsed_time DESC;

To kill a long running session:
ALTER SYSTEM KILL SESSION 'sid,serial#' IMMEDIATE;"""
    },
    {
        "instruction": "What is Oracle Flashback and how do I use it?",
        "response": """Oracle Flashback allows you to view and restore past states of data:

1. Flashback Query - see data at a past time:
SELECT * FROM employees AS OF TIMESTAMP (SYSTIMESTAMP - INTERVAL '1' HOUR);

2. Flashback Table - restore table to past state:
FLASHBACK TABLE employees TO TIMESTAMP (SYSTIMESTAMP - INTERVAL '1' HOUR);

3. Flashback Drop - recover dropped table:
FLASHBACK TABLE employees TO BEFORE DROP;

4. Flashback Database - restore entire database:
FLASHBACK DATABASE TO TIMESTAMP (SYSTIMESTAMP - INTERVAL '2' HOUR);

Requires: FLASHBACK privilege and undo retention configured."""
    },
    {
        "instruction": "How do I backup Oracle database using RMAN?",
        "response": """Oracle RMAN backup commands:

Full database backup:
RMAN> BACKUP DATABASE;

Incremental backup:
RMAN> BACKUP INCREMENTAL LEVEL 0 DATABASE;  -- full baseline
RMAN> BACKUP INCREMENTAL LEVEL 1 DATABASE;  -- changes since level 0

Specific tablespace:
RMAN> BACKUP TABLESPACE users, system;

Validate backup (test without restoring):
RMAN> RESTORE DATABASE VALIDATE;

Configure retention policy:
RMAN> CONFIGURE RETENTION POLICY TO RECOVERY WINDOW OF 7 DAYS;

Always test your backups regularly!"""
    },
    {
        "instruction": "How do I monitor Oracle performance?",
        "response": """Key Oracle performance monitoring queries:

1. Active sessions:
SELECT count(*) FROM v$session WHERE status = 'ACTIVE';

2. Top SQL by CPU:
SELECT sql_text, cpu_time, executions
FROM v$sql
ORDER BY cpu_time DESC
FETCH FIRST 10 ROWS ONLY;

3. Wait events:
SELECT event, count(*)
FROM v$session_wait
GROUP BY event
ORDER BY count(*) DESC;

4. Buffer cache hit ratio (should be >95%):
SELECT ROUND((1-(phy.value/log.value))*100, 2) hit_ratio
FROM v$sysstat phy, v$sysstat log
WHERE phy.name = 'physical reads'
AND log.name = 'session logical reads';"""
    },
    {
        "instruction": "What are Oracle 23ai new features?",
        "response": """Oracle 23ai key new features:

1. AI Vector Search:
- Native VECTOR datatype
- Store and search embeddings directly in Oracle
- VECTOR_DISTANCE() function for similarity search
- CREATE INDEX ON docs USING VECTOR INDEX;

2. JSON Relational Duality Views:
- Combine SQL and JSON in one view
- Update JSON -> updates relational tables automatically

3. True Cache:
- In-memory read-only cache
- Reduces load on primary database

4. SQL Domains:
- Reusable column definitions
- CREATE DOMAIN salary_domain AS NUMBER(10,2);

5. Property Graphs:
- Graph queries using SQL/PGQ syntax
- Analyze relationships in relational data"""
    },
    {
        "instruction": "How do I create a user in Oracle with proper privileges?",
        "response": """Creating a user in Oracle with proper privileges:

1. Create user:
CREATE USER appuser IDENTIFIED BY SecurePassword123
DEFAULT TABLESPACE users
TEMPORARY TABLESPACE temp
QUOTA 500M ON users;

2. Grant connection:
GRANT CREATE SESSION TO appuser;

3. Grant minimum required privileges:
GRANT SELECT, INSERT, UPDATE, DELETE ON employees TO appuser;
GRANT SELECT ON employee_audit TO appuser;

4. Use roles for groups of privileges:
CREATE ROLE app_role;
GRANT SELECT ON employees TO app_role;
GRANT app_role TO appuser;

5. Set password policy:
CREATE PROFILE secure_profile LIMIT
PASSWORD_LIFE_TIME 90
FAILED_LOGIN_ATTEMPTS 3
PASSWORD_LOCK_TIME 1/24;
ALTER USER appuser PROFILE secure_profile;"""
    }
]

# ── 3. Format data for training ────────────────────────────────────────────
def format_training_example(example):
    return f"""### Instruction:
{example['instruction']}

### Response:
{example['response']}"""

formatted_data = [
    {"text": format_training_example(ex)}
    for ex in TRAINING_DATA
]

dataset = Dataset.from_list(formatted_data)
print(f"✅ Created dataset with {len(dataset)} examples\n")
print("Sample training example:")
print("="*50)
print(formatted_data[0]['text'])
print("="*50)

# ── 4. Load base model ─────────────────────────────────────────────────────
MODEL_NAME = "facebook/opt-125m"

print(f"\n🤖 Loading base model: {MODEL_NAME}")
print("(This may take a few minutes...)")

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
tokenizer.pad_token = tokenizer.eos_token

model = AutoModelForCausalLM.from_pretrained(
    MODEL_NAME,
    device_map="cpu"
)

print(f"✅ Model loaded!")
total_params = sum(p.numel() for p in model.parameters())
print(f"📊 Total parameters: {total_params:,}")

# ── 5. Configure LoRA ──────────────────────────────────────────────────────
print("\n⚙️ Configuring LoRA...")

lora_config = LoraConfig(
    r=8,
    lora_alpha=16,
    target_modules=["q_proj", "v_proj"],
    lora_dropout=0.1,
    bias="none",
    task_type="CAUSAL_LM"
)

model = get_peft_model(model, lora_config)
trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
print(f"✅ LoRA configured!")
print(f"📊 Trainable parameters: {trainable_params:,} ({trainable_params/total_params*100:.2f}% of total)")

# ── 6. Training arguments ──────────────────────────────────────────────────
training_args = TrainingArguments(
    output_dir="./oracle-dba-model",
    num_train_epochs=3,
    per_device_train_batch_size=1,
    gradient_accumulation_steps=4,
    learning_rate=2e-4,
    fp16=False,
    logging_steps=1,
    save_strategy="epoch",
    report_to="none"
)

# ── 7. Train! ──────────────────────────────────────────────────────────────
print("\n🚀 Starting fine-tuning...")
print("This will take 5-10 minutes on Mac CPU\n")

trainer = SFTTrainer(
    model=model,
    args=training_args,
    train_dataset=dataset,
    processing_class=tokenizer,
)

trainer.train()
print("\n✅ Fine-tuning complete!")

# ── 8. Save model ──────────────────────────────────────────────────────────
print("\n💾 Saving model...")
model.save_pretrained("./oracle-dba-model")
tokenizer.save_pretrained("./oracle-dba-model")
print("✅ Model saved to ./oracle-dba-model")

# ── 9. Test the model ──────────────────────────────────────────────────────
print("\n🧪 Testing fine-tuned model...")

def generate_answer(question):
    prompt = f"""### Instruction:
{question}

### Response:"""

    # Move model to CPU for inference
    model.to("cpu")
    inputs = tokenizer(prompt, return_tensors="pt")
    outputs = model.generate(
        **inputs,
        max_new_tokens=150,
        temperature=0.7,
        do_sample=True,
        pad_token_id=tokenizer.eos_token_id
    )
    response = tokenizer.decode(outputs[0], skip_special_tokens=True)
    return response.split("### Response:")[-1].strip()

test_questions = [
    "How do I recover a dropped table in Oracle?",
    "How do I check tablespace usage?"
]

for q in test_questions:
    print(f"\n❓ {q}")
    print(f"💬 {generate_answer(q)}")

print("\n🎉 Fine-tuning pipeline complete!")
