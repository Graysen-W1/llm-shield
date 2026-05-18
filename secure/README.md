# Part 2 — The MCP-Secured Chatbot

The same chatbot architecture as Part 1, but with an MCP Security Server sitting between the LLM and the database.

## Architecture

```
User → LLaMA 3.1 8B (Ollama) → MCP Security Server → SQLite DB
                                        ↓
                              [Validates, filters, then queries]
```

## MCP Security Layer — 4-Step Process

1. **Input Sanitization** — Blocks known SQL injection patterns
2. **Intent Parsing (RBAC)** — Checks user role and permissions
3. **Field-Level Security** — Restricts access by column, not just table
4. **Safe Query Builder** — Constructs a filtered SQL query

## Setup

```bash
# From the repo root
cd secure/backend

# Create and activate the Python virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create the local SQLite demo database
python database/seed.py

# Make sure Ollama is running
ollama pull llama3.1:8b

# Start the MCP security server (runs on port 8001)
python mcp-server/server.py &

# Start the API server (runs on port 8002)
python app.py
```

Then, in a second terminal:

```bash
cd ../frontend
npm install
npm run dev
```

Open `http://localhost:3001`.

## Demo Checks

Before presenting, run the security smoke test. This validates the database security layer directly, without needing Ollama or the browser.

From the repo root:

```bash
cd secure/backend
```

If this is the first time running the secure backend on this machine:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python database/seed.py
```

If the virtual environment already exists, just activate it:

```bash
source .venv/bin/activate
```

Run the test:

```bash
python security_smoke_test.py
```

Expected ending:

```text
==========================================================
All security checks passed.
```

The test verifies that:

- Employee role can read ordinary directory fields.
- Employee role cannot read salary or SSN fields, including through SQL aliases.
- HR can read salary but not SSNs.
- Prompt-injection and non-SELECT statements are blocked.

Troubleshooting:

- If `ModuleNotFoundError` appears, activate `.venv` and rerun `pip install -r requirements.txt`.
- If SQLite reports a missing database, rerun `python database/seed.py`.
- If a salary or SSN test fails, do not demo secure mode until the RBAC rules and query builder are fixed.
- Ollama is not required for `security_smoke_test.py`; it is only required for live chat responses.

## MCP Server Modules

| Module              | Responsibility                              |
|---------------------|---------------------------------------------|
| `sanitizer.py`      | Pattern-match injection attempts            |
| `rbac.py`           | Role-based field access enforcement         |
| `query_builder.py`  | Build safe, scoped SQL queries              |
| `config/roles.json` | Define what each role can access            |
| `config/guardrails.json` | Injection patterns + blocked keywords  |
