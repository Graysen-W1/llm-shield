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
# Install dependencies
pip install -r requirements.txt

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

Before presenting, run this from `secure/backend`:

```bash
python security_smoke_test.py
```

It verifies that:

- Employee role can read ordinary directory fields.
- Employee role cannot read salary or SSN fields, including through SQL aliases.
- HR can read salary but not SSNs.
- Prompt-injection and non-SELECT statements are blocked.

## MCP Server Modules

| Module              | Responsibility                              |
|---------------------|---------------------------------------------|
| `sanitizer.py`      | Pattern-match injection attempts            |
| `rbac.py`           | Role-based field access enforcement         |
| `query_builder.py`  | Build safe, scoped SQL queries              |
| `config/roles.json` | Define what each role can access            |
| `config/guardrails.json` | Injection patterns + blocked keywords  |
