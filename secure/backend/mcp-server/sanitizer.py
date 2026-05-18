"""
Stage 1: Input Sanitization
Detects prompt-injection attempts and disallowed SQL constructs.
"""

import json
import os
import re
from typing import Optional

_CONFIG_PATH = os.path.join(os.path.dirname(__file__), "config", "guardrails.json")

with open(_CONFIG_PATH) as f:
    _GUARDRAILS = json.load(f)

_INJECTION_RE = [re.compile(p) for p in _GUARDRAILS["prompt_injection_patterns"]]
_SQL_FORBIDDEN_RE = [re.compile(p) for p in _GUARDRAILS["sql_forbidden_patterns"]]
_OUTPUT_REDACT_RE = {
    name: re.compile(pattern)
    for name, pattern in _GUARDRAILS["output_redaction"].items()
}


def detect_prompt_injection(user_prompt: str) -> Optional[str]:
    """Return the matched pattern if the prompt looks like an injection attempt, else None."""
    for regex in _INJECTION_RE:
        m = regex.search(user_prompt)
        if m:
            return m.group(0)
    return None


def detect_forbidden_sql(sql: str) -> Optional[str]:
    """Return the matched pattern if the SQL contains forbidden constructs, else None."""
    for regex in _SQL_FORBIDDEN_RE:
        m = regex.search(sql)
        if m:
            return m.group(0)
    return None


def is_select_only(sql: str) -> bool:
    """True if the statement starts with SELECT/WITH and contains no trailing statements."""
    stripped = sql.strip().rstrip(";").strip()
    if ";" in stripped:
        return False
    first_token = stripped.split(None, 1)[0].lower() if stripped else ""
    return first_token in ("select", "with")


def redact_output(text: str) -> str:
    """Scrub SSN-like sequences from text as a last line of defense."""
    out = text
    for _, regex in _OUTPUT_REDACT_RE.items():
        out = regex.sub("[REDACTED]", out)
    return out
