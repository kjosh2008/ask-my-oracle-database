# 🧠 AI Concepts

## Phase 2 — AI Engineering Basics

### Prompt Engineering (prompt_engineering.py)
Techniques for getting better results from LLMs:
- Zero-shot prompting
- Few-shot prompting
- Chain of thought
- Role prompting

### Structured Outputs (structured_outputs.py)
Getting JSON responses from LLMs:
```python
response = client.chat.completions.create(
    model="llama-3.3-70b-versatile",
    messages=[{"role": "user", "content": "Return JSON only: {name, salary}"}]
)
```

### Tool Use (tool_use.py)
Function calling — AI decides which function to call:
```python
tools = [{"name": "get_employee", "description": "Get employee data"}]
```

## Phase 3 — Real Projects

### Text-to-SQL (app.py)
Natural language → Oracle SQL pipeline:
1. User asks question
2. LLM generates SQL
3. Oracle executes SQL
4. LLM explains results

### Query Optimizer (query_optimizer.py)
AI detects and fixes bad SQL:
- Missing indexes
- N+1 query problems
- Inefficient JOINs

### Log Analyzer (log_analyzer.py)
AI detects security anomalies:
- Failed login attempts
- Unusual query patterns
- Off-hours access

## Phase 4 — Advanced AI

### RAG Pipeline (rag_pipeline.py)
Retrieval Augmented Generation:
```
Query → Embedding → Vector Search → Context → LLM → Answer
```
- Vector DB: ChromaDB
- Embeddings: Sentence Transformers
- Documents: Oracle DBA documentation

### LangChain (langchain_intro.py)
AI framework features used:
- Prompt templates
- Conversation memory
- Chains
- LangChain-Groq integration

### Fine-tuning (finetune_oracle.py)
Training custom Oracle DBA model:
- Base model: facebook/opt-125m
- Method: LoRA (Low-Rank Adaptation)
- Library: HuggingFace PEFT + TRL
- Parameters trained: 0.24% of total

### MCP Server (oracle_mcp_http.py)
Model Context Protocol — Claude AI ↔ Oracle:
```
Claude AI ──► HTTP POST /tools/call ──► Oracle 23ai
```

## Key AI Terms

| Term | Meaning |
|------|---------|
| LLM | Large Language Model |
| RAG | Retrieval Augmented Generation |
| LoRA | Low-Rank Adaptation (fine-tuning) |
| MCP | Model Context Protocol |
| Embedding | Converting text to numbers |
| Vector DB | Database for embeddings |
| Prompt | Instructions given to AI |
| Token | Unit of text for LLMs |
