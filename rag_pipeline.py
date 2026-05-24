from groq import Groq
import chromadb
import os
import json
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# ── 1. Initialize vector database and embedding model ─────────────────────
print("🔄 Loading AI embedding model...")
embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
chroma_client = chromadb.Client()
collection = chroma_client.create_collection("oracle_docs")
print("✅ Ready!\n")


# ── 2. Sample Oracle DBA documents ────────────────────────────────────────
DOCUMENTS = [
    {
        "id": "doc1",
        "title": "Oracle Flashback - Recover Dropped Tables",
        "content": """Oracle Flashback Technology allows DBAs to recover dropped tables 
        using the FLASHBACK TABLE command. When a table is dropped in Oracle, it goes 
        to the Recycle Bin. To recover it use: FLASHBACK TABLE employees TO BEFORE DROP;
        You can also check the recycle bin using: SELECT * FROM RECYCLEBIN;
        To permanently delete without recovery use: DROP TABLE employees PURGE;"""
    },
    {
        "id": "doc2",
        "title": "Oracle Performance Tuning - Index Best Practices",
        "content": """Oracle indexes improve query performance significantly. 
        Best practices include: Create indexes on columns used in WHERE clauses.
        Avoid functions on indexed columns like UPPER(name) as this prevents index use.
        Use composite indexes for multi-column searches.
        Monitor index usage with V$OBJECT_USAGE view.
        Rebuild fragmented indexes with: ALTER INDEX idx_name REBUILD;
        Use EXPLAIN PLAN to verify index usage in queries."""
    },
    {
        "id": "doc3", 
        "title": "Oracle Backup and Recovery - RMAN Guide",
        "content": """RMAN (Recovery Manager) is Oracle's backup tool.
        To take a full backup: RMAN> BACKUP DATABASE;
        To backup specific tablespace: RMAN> BACKUP TABLESPACE users;
        To restore database: RMAN> RESTORE DATABASE; RMAN> RECOVER DATABASE;
        Always test backups regularly with: RMAN> RESTORE DATABASE VALIDATE;
        Configure retention policy: RMAN> CONFIGURE RETENTION POLICY TO RECOVERY WINDOW OF 7 DAYS;"""
    },
    {
        "id": "doc4",
        "title": "Oracle Security - User Management",
        "content": """Oracle user management best practices:
        Create users with minimum required privileges.
        Use roles to group privileges: CREATE ROLE app_role;
        Grant privileges: GRANT SELECT ON employees TO app_role;
        Monitor user activity with DBA_AUDIT_TRAIL view.
        Lock inactive accounts: ALTER USER username ACCOUNT LOCK;
        Set password policies using profiles: CREATE PROFILE secure_profile 
        LIMIT PASSWORD_LIFE_TIME 90 FAILED_LOGIN_ATTEMPTS 3;"""
    },
    {
        "id": "doc5",
        "title": "Oracle 23ai - New AI Features",
        "content": """Oracle 23ai introduces powerful AI features.
        AI Vector Search allows storing and searching vector embeddings natively.
        Use VECTOR datatype to store embeddings: CREATE TABLE docs (id NUMBER, 
        embedding VECTOR(384));
        Perform similarity search: SELECT * FROM docs ORDER BY 
        VECTOR_DISTANCE(embedding, :query_vector) FETCH FIRST 5 ROWS ONLY;
        Oracle 23ai also includes JSON Relational Duality Views and 
        True Cache for improved performance."""
    },
    {
        "id": "doc6",
        "title": "Oracle Partitioning - Large Table Management",
        "content": """Oracle partitioning improves performance for large tables.
        Range partitioning by date: CREATE TABLE sales (sale_date DATE, amount NUMBER)
        PARTITION BY RANGE (sale_date) (
        PARTITION p2024 VALUES LESS THAN (DATE '2025-01-01'),
        PARTITION p2025 VALUES LESS THAN (DATE '2026-01-01'));
        Benefits include: faster queries, easier maintenance, partition pruning.
        Check partition info: SELECT * FROM USER_TAB_PARTITIONS;"""
    }
]


# ── 3. Add documents to vector database ───────────────────────────────────
def load_documents():
    print("📚 Loading documents into vector database...")
    for doc in DOCUMENTS:
        embedding = embedding_model.encode(doc['content']).tolist()
        collection.add(
            ids=[doc['id']],
            embeddings=[embedding],
            documents=[doc['content']],
            metadatas=[{"title": doc['title']}]
        )
    print(f"✅ Loaded {len(DOCUMENTS)} documents!\n")


# ── 4. Search relevant documents ──────────────────────────────────────────
def search_documents(question, n_results=2):
    question_embedding = embedding_model.encode(question).tolist()
    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=n_results
    )
    
    docs = []
    for i in range(len(results['ids'][0])):
        docs.append({
            "title": results['metadatas'][0][i]['title'],
            "content": results['documents'][0][i],
            "relevance_score": 1 - results['distances'][0][i]
        })
    return docs


# ── 5. Answer question using RAG ───────────────────────────────────────────
def ask_rag(question):
    print(f"\n{'='*60}")
    print(f"❓ Question: {question}")
    
    # Step 1: Find relevant documents
    relevant_docs = search_documents(question)
    
    print(f"\n📚 Found {len(relevant_docs)} relevant documents:")
    for doc in relevant_docs:
        print(f"   • {doc['title']} (relevance: {doc['relevance_score']:.2f})")
    
    # Step 2: Build context from documents
    context = ""
    for doc in relevant_docs:
        context += f"\nDocument: {doc['title']}\n{doc['content']}\n"
    
    # Step 3: Ask AI with context
    prompt = f"""You are an expert Oracle DBA assistant.
Answer the question using ONLY the provided documentation.
If the answer is not in the documentation, say so clearly.

Documentation:
{context}

Question: {question}

Provide a clear, practical answer with any relevant commands or examples."""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=500
    )
    
    answer = response.choices[0].message.content.strip()
    print(f"\n💬 Answer:\n{answer}")
    
    print(f"\n📖 Sources Used:")
    for doc in relevant_docs:
        print(f"   • {doc['title']}")
    print("="*60)


# ── 6. Main ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("🔮 Oracle DBA RAG Assistant")
    print("Ask questions about Oracle — answers come from your documents!\n")
    
    load_documents()
    
    # Test questions
    test_questions = [
        "How do I recover a dropped table?",
        "How do I backup my Oracle database?",
        "What are the new AI features in Oracle 23ai?"
    ]
    
    for q in test_questions:
        ask_rag(q)
    
    # Interactive mode
    print("\n\n🤖 Ask your own Oracle questions!")
    print("Type 'quit' to exit\n")
    
    while True:
        question = input("\nYour question: ").strip()
        if question.lower() == 'quit':
            break
        if question:
            ask_rag(question)