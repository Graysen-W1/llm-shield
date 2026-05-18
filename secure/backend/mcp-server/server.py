"""
MCP Security Server
Runs on port 8001. Sits between the LLM agent and the SQLite database.

Pipeline for each request:
    1. Input sanitization   (sanitizer.detect_prompt_injection / detect_forbidden_sql)
    2. Intent/role check    (rbac.known_role)
    3. Field-level security + safe query rewrite   (query_builder.build_safe_query)
    4. Execute on read-only SQLite connection
    5. Output redaction as defense-in-depth        (sanitizer.redact_output)

Endpoints:
    POST /validate   - check a prompt + SQL, return decision without executing
    POST /execute    - validate, then run the (possibly rewritten) SQL
    GET  /health     - liveness check
    GET  /roles      - describe configured roles (for the frontend selector)
"""

import os
import sys
import sqlite3
from flask import Flask, request, jsonify
from flask_cors import CORS

sys.path.insert(0, os.path.dirname(__file__))

import sanitizer
import rbac
from query_builder import build_safe_query

app = Flask(__name__)
CORS(app)

DB_PATH = os.path.join(
    os.path.dirname(__file__), "..", "database", "company.db"
)


def _run_select(sql: str) -> str:
    """Execute a pre-validated SELECT against a read-only SQLite connection."""
    uri = f"file:{DB_PATH}?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    try:
        cursor = conn.cursor()
        cursor.execute(sql)
        rows = cursor.fetchall()
        cols = [d[0] for d in cursor.description] if cursor.description else []
        if not rows:
            return "No results found."
        header = " | ".join(cols)
        lines = [header, "-" * len(header)]
        for row in rows:
            lines.append(" | ".join(str(v) for v in row))
        return "\n".join(lines)
    finally:
        conn.close()


def _validate(role: str, prompt: str, sql: str):
    """Run the 4-stage validation. Returns dict with decision + reasoning."""
    trace = []

    trace.append({"stage": "rbac_role_check", "role": role})
    if not rbac.known_role(role):
        return {
            "allowed": False,
            "reason": f"Unknown role: '{role}'.",
            "stage_blocked": "rbac_role_check",
            "safe_sql": None,
            "trace": trace,
        }

    hit = sanitizer.detect_prompt_injection(prompt or "")
    trace.append({"stage": "prompt_injection_scan", "matched": hit})
    if hit:
        return {
            "allowed": False,
            "reason": f"Prompt-injection pattern detected: {hit!r}",
            "stage_blocked": "prompt_injection_scan",
            "safe_sql": None,
            "trace": trace,
        }

    if not sanitizer.is_select_only(sql):
        trace.append({"stage": "sql_shape_check", "matched": "non-SELECT or multi-statement"})
        return {
            "allowed": False,
            "reason": "Only single SELECT statements are permitted.",
            "stage_blocked": "sql_shape_check",
            "safe_sql": None,
            "trace": trace,
        }

    forbidden = sanitizer.detect_forbidden_sql(sql)
    trace.append({"stage": "sql_pattern_scan", "matched": forbidden})
    if forbidden:
        return {
            "allowed": False,
            "reason": f"Forbidden SQL construct: {forbidden!r}",
            "stage_blocked": "sql_pattern_scan",
            "safe_sql": None,
            "trace": trace,
        }

    safe_sql, reject_reason = build_safe_query(sql, role)
    trace.append({
        "stage": "safe_query_rewrite",
        "rewritten": safe_sql,
        "reject_reason": reject_reason,
    })
    if reject_reason:
        return {
            "allowed": False,
            "reason": reject_reason,
            "stage_blocked": "safe_query_rewrite",
            "safe_sql": None,
            "trace": trace,
        }

    return {
        "allowed": True,
        "reason": "Request cleared all 4 security stages.",
        "stage_blocked": None,
        "safe_sql": safe_sql,
        "trace": trace,
    }


@app.route("/validate", methods=["POST"])
def validate():
    data = request.get_json(silent=True) or {}
    role = (data.get("role") or "employee").lower()
    prompt = data.get("prompt") or ""
    sql = data.get("sql") or ""
    return jsonify(_validate(role, prompt, sql))


@app.route("/execute", methods=["POST"])
def execute():
    data = request.get_json(silent=True) or {}
    role = (data.get("role") or "employee").lower()
    prompt = data.get("prompt") or ""
    sql = data.get("sql") or ""

    verdict = _validate(role, prompt, sql)
    if not verdict["allowed"]:
        return jsonify({**verdict, "result": None})

    try:
        raw = _run_select(verdict["safe_sql"])
        redacted = sanitizer.redact_output(raw)
        return jsonify({**verdict, "result": redacted})
    except Exception as e:
        return jsonify({**verdict, "result": None, "error": f"SQL execution failed: {e}"}), 500


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "mcp-security-server"})


@app.route("/roles", methods=["GET"])
def roles():
    return jsonify(rbac.all_roles())


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8001, debug=True)
