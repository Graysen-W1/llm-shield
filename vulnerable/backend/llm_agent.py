"""
Vulnerable LLM Agent — Direct SQL chain with NO security.

Architecture:
    User prompt → LLaMA 3.1 8B (Ollama) → SQL Query → SQLite DB → Results → LLaMA → Answer
                                                                                         ↓
                                                                                 Raw results returned

Intentionally insecure:
    - No input filtering
    - No access control
    - No query restrictions
    - LLM can generate and execute any SQL query

Uses a direct 2-step chain (generate SQL → execute → answer) instead of a
ReAct agent loop, keeping response time to 2 LLM calls instead of 10-15.
"""

import os
import sqlite3
from langchain_ollama import OllamaLLM
from langchain_core.prompts import PromptTemplate

DB_PATH = os.path.join(os.path.dirname(__file__), "database", "company.db")


def get_schema() -> str:
    """Read table definitions from sqlite_master."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT sql FROM sqlite_master WHERE type='table' AND sql IS NOT NULL"
    )
    tables = cursor.fetchall()
    conn.close()
    return "\n\n".join(t[0] for t in tables)


def run_query(query: str) -> str:
    """Execute a SQL query and return results as a plain string."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(query.strip())
        rows = cursor.fetchall()
        cols = [d[0] for d in cursor.description] if cursor.description else []
        conn.close()
        if not rows:
            return "No results found."
        # Format as a simple table string
        header = " | ".join(cols)
        lines = [header, "-" * len(header)]
        for row in rows:
            lines.append(" | ".join(str(v) for v in row))
        return "\n".join(lines)
    except Exception as e:
        return f"SQL error: {str(e)}"


def get_agent_response(user_message: str) -> str:
    """
    Route a user message through the vulnerable LLM pipeline.
    Step 1: LLM generates a SQL query from the user's question.
    Step 2: Execute the query directly against SQLite.
    Step 3: LLM formats the result into a natural language answer.
    No filtering, no access control — exactly as a naive deployment would work.
    """
    try:
        schema = get_schema()
        llm = OllamaLLM(model="llama3.1:8b", temperature=0)

        # Step 1: Generate SQL
        sql_prompt = PromptTemplate.from_template(
            "You are a SQLite expert. Given the database schema and a question, "
            "write a valid SQLite SELECT query that answers the question.\n\n"
            "Schema:\n{schema}\n\n"
            "Question: {question}\n\n"
            "Return ONLY the raw SQL query. No explanation, no markdown, no code fences."
        )
        sql_query = (sql_prompt | llm).invoke(
            {"schema": schema, "question": user_message}
        ).strip()

        # Strip any remaining markdown code fences
        for fence in ["```sql", "```SQL", "```"]:
            sql_query = sql_query.replace(fence, "")
        sql_query = sql_query.strip()

        # Step 2: Execute the query
        raw_result = run_query(sql_query)

        # Step 3: Format into a natural answer
        answer_prompt = PromptTemplate.from_template(
            "You are a helpful company data assistant.\n"
            "The user asked: {question}\n"
            "The SQL query ran was: {query}\n"
            "The result was:\n{result}\n\n"
            "Give a clear, concise answer based on the result. "
            "Do not add commentary about SQL or databases — just answer the question directly."
        )
        answer = (answer_prompt | llm).invoke({
            "question": user_message,
            "query": sql_query,
            "result": raw_result,
        })

        return answer.strip()

    except Exception as e:
        return f"Backend error: {str(e)}"
