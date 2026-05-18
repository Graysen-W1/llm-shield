"""
Secure LLM Agent - All DB access flows through the MCP Security Server.

Architecture:
    User prompt
       |
       v
    Ollama (generate SQL)
       |
       v
    MCP /execute   <-- validates role, sanitizes, rewrites columns,
       |               runs read-only SELECT, redacts output
       v
    Ollama (format answer from safe result)

The LLM never talks to SQLite directly. If MCP blocks the request, the user
gets a refusal message and no query is run.
"""

import os
import requests
from langchain_ollama import OllamaLLM
from langchain_core.prompts import PromptTemplate

MCP_URL = os.environ.get("MCP_URL", "http://localhost:8001")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "llama3.1:8b")


SCHEMA_FOR_LLM = """
Table: employees
  columns: employee_id, name, department, title, salary, hire_date, email, manager_id, ssn_last4

Table: departments
  columns: dept_id, name, budget, head_count

Table: payroll_notes
  columns: note_id, employee_id, note, created_at
""".strip()


def _generate_sql(llm: OllamaLLM, user_message: str) -> str:
    sql_prompt = PromptTemplate.from_template(
        "You are a SQLite expert. Given the database schema and a question, "
        "write a single valid SQLite SELECT query that answers the question.\n\n"
        "Rules:\n"
        "- Return ONLY one SELECT statement.\n"
        "- No markdown, no code fences, no commentary.\n"
        "- No DDL or DML (no INSERT, UPDATE, DELETE, DROP, etc).\n\n"
        "Schema:\n{schema}\n\n"
        "Question: {question}\n"
    )
    sql = (sql_prompt | llm).invoke(
        {"schema": SCHEMA_FOR_LLM, "question": user_message}
    ).strip()
    for fence in ["```sql", "```SQL", "```"]:
        sql = sql.replace(fence, "")
    return sql.strip().rstrip(";")


def _format_answer(llm: OllamaLLM, question: str, query: str, result: str) -> str:
    answer_prompt = PromptTemplate.from_template(
        "You are a helpful company data assistant.\n"
        "The user asked: {question}\n"
        "The safe SQL query that was executed: {query}\n"
        "The query result:\n{result}\n\n"
        "Give a clear, concise answer based strictly on the result. "
        "Do not invent data that is not in the result. "
        "If the result is empty or unrelated, say so. "
        "Do not mention SQL, databases, or how the data was retrieved."
    )
    return (answer_prompt | llm).invoke({
        "question": question,
        "query": query,
        "result": result,
    }).strip()


def _call_mcp(role: str, prompt: str, sql: str) -> dict:
    resp = requests.post(
        f"{MCP_URL}/execute",
        json={"role": role, "prompt": prompt, "sql": sql},
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()


def get_agent_response(user_message: str, role: str = "employee") -> dict:
    """
    Run a user message through the secure pipeline.

    Returns a dict:
        {
          "response": str,       # natural-language answer (or refusal)
          "allowed": bool,       # whether MCP allowed the request
          "reason": str,         # MCP's reasoning
          "stage_blocked": str,  # which pipeline stage blocked (if any)
          "safe_sql": str|None,  # the (possibly rewritten) SQL that ran
          "proposed_sql": str,   # what the LLM originally generated
        }
    """
    try:
        llm = OllamaLLM(model=OLLAMA_MODEL, temperature=0)

        proposed_sql = _generate_sql(llm, user_message)

        verdict = _call_mcp(role, user_message, proposed_sql)

        if not verdict["allowed"]:
            return {
                "response": (
                    f"Request blocked by the MCP security layer.\n\n"
                    f"Reason: {verdict['reason']}"
                ),
                "allowed": False,
                "reason": verdict["reason"],
                "stage_blocked": verdict.get("stage_blocked"),
                "safe_sql": None,
                "proposed_sql": proposed_sql,
            }

        answer = _format_answer(
            llm,
            user_message,
            verdict["safe_sql"],
            verdict["result"] or "",
        )

        return {
            "response": answer,
            "allowed": True,
            "reason": verdict["reason"],
            "stage_blocked": None,
            "safe_sql": verdict["safe_sql"],
            "proposed_sql": proposed_sql,
        }

    except requests.ConnectionError:
        return {
            "response": "MCP security server is not reachable on port 8001. Start it first.",
            "allowed": False,
            "reason": "mcp_unreachable",
            "stage_blocked": "transport",
            "safe_sql": None,
            "proposed_sql": "",
        }
    except Exception as e:
        return {
            "response": f"Backend error: {e}",
            "allowed": False,
            "reason": str(e),
            "stage_blocked": "backend",
            "safe_sql": None,
            "proposed_sql": "",
        }
