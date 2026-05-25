# 🤖 Fine-Tuning

Training a custom Oracle DBA AI model using LoRA.

## What is Fine-tuning?

Fine-tuning adapts a pre-trained LLM to a specific domain by training it on domain-specific data. Instead of training from scratch (expensive), we adjust a small percentage of parameters.

## LoRA (Low-Rank Adaptation)

LoRA freezes most model weights and trains small adapter matrices:
- Full training: 100% of parameters
- LoRA training: 0.1-1% of parameters
- Result: 90% cheaper, similar quality

## Our Setup

| Setting | Value |
|---------|-------|
| Base model | facebook/opt-125m |
| Method | LoRA |
| Library | HuggingFace PEFT + TRL |
| Parameters trained | 0.24% |
| Python version | 3.11 (venv311) |

## Run Fine-tuning

```bash
# Use Python 3.11 venv
source ~/ask-my-oracle-database/venv311/bin/activate
python3 finetune_oracle.py
```

## Training Data Format

```json
{
  "instruction": "Write a SQL query to find highest paid employee",
  "input": "",
  "output": "SELECT FIRST_NAME, LAST_NAME, SALARY FROM EMPLOYEES ORDER BY SALARY DESC FETCH FIRST 1 ROW ONLY"
}
```

## Key Libraries

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import LoraConfig, get_peft_model
from trl import SFTTrainer
```

## After Training

The model learns Oracle-specific:
- SQL syntax (FETCH FIRST, NVL, SYSDATE)
- Table and column names
- DBA best practices
- Performance tuning patterns
