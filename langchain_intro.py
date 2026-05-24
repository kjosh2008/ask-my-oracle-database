from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.chat_history import InMemoryChatMessageHistory as ChatMessageHistory
import os
from dotenv import load_dotenv

load_dotenv()

# ── 1. Initialize Groq with LangChain ─────────────────────────────────────
llm = ChatGroq(
    api_key=os.getenv("GROQ_API_KEY"),
    model="llama-3.3-70b-versatile"
)

print("🦜 LangChain + Groq initialized!\n")


# ── 2. Basic Chain ─────────────────────────────────────────────────────────
print("="*60)
print("📝 Example 1: Basic Chain")
print("="*60)

prompt = ChatPromptTemplate.from_template(
    "You are an Oracle DBA expert. Answer this question: {question}"
)

chain = prompt | llm | StrOutputParser()
result = chain.invoke({"question": "What is an Oracle tablespace?"})
print(result)


# ── 3. Multi-step Chain ────────────────────────────────────────────────────
print("\n" + "="*60)
print("📝 Example 2: Multi-Step Chain")
print("="*60)

sql_prompt = ChatPromptTemplate.from_template(
    """You are an Oracle SQL expert.
Write an Oracle SQL query to answer: {question}
Return ONLY the SQL query, no explanation."""
)

explain_prompt = ChatPromptTemplate.from_template(
    """Explain this Oracle SQL query in simple terms for a non-technical person:
{sql}
Keep it to 2-3 sentences."""
)

sql_chain = sql_prompt | llm | StrOutputParser()
explain_chain = explain_prompt | llm | StrOutputParser()

question = "Who are the top 3 highest paid employees?"
sql = sql_chain.invoke({"question": question})
explanation = explain_chain.invoke({"sql": sql})

print(f"Question: {question}")
print(f"\nGenerated SQL:\n{sql}")
print(f"\nExplanation:\n{explanation}")


# ── 4. Conversation with Memory ────────────────────────────────────────────
print("\n" + "="*60)
print("📝 Example 3: Conversation with Memory")
print("="*60)

history = ChatMessageHistory()

def chat_with_memory(question):
    messages = [
        ("system", "You are an expert Oracle DBA assistant. Remember conversation context.")
    ]

    for msg in history.messages:
        if isinstance(msg, HumanMessage):
            messages.append(("human", msg.content))
        elif isinstance(msg, AIMessage):
            messages.append(("ai", msg.content))

    messages.append(("human", question))

    prompt_template = ChatPromptTemplate.from_messages(messages)
    chain = prompt_template | llm | StrOutputParser()
    response = chain.invoke({})

    history.add_user_message(question)
    history.add_ai_message(response)

    return response

q1 = "What is an Oracle index?"
print(f"Q1: {q1}")
print(f"A1: {chat_with_memory(q1)}\n")

q2 = "How do I create one?"
print(f"Q2: {q2}")
print(f"A2: {chat_with_memory(q2)}\n")

q3 = "When should I avoid using it?"
print(f"Q3: {q3}")
print(f"A3: {chat_with_memory(q3)}\n")


# ── 5. Advanced Prompt Template ────────────────────────────────────────────
print("="*60)
print("📝 Example 4: Advanced Prompt Template")
print("="*60)

review_prompt = ChatPromptTemplate.from_template(
    """You are a {role} with {years} years of experience.
Review this SQL query for a {database} database:
{query}

Provide:
1. Performance rating (1-10)
2. Top 3 issues
3. Improved version"""
)

review_chain = review_prompt | llm | StrOutputParser()

result = review_chain.invoke({
    "role": "Senior DBA",
    "years": "15",
    "database": "Oracle 23ai",
    "query": "SELECT * FROM EMPLOYEES WHERE UPPER(LAST_NAME) = 'SMITH'"
})

print(result)