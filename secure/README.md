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

# Start the API server (runs on port 5000)
python app.py
```

Then open `frontend/index.html` in your browser.

## MCP Server Modules

| Module              | Responsibility                              |
|---------------------|---------------------------------------------|
| `sanitizer.py`      | Pattern-match injection attempts            |
| `rbac.py`           | Role-based field access enforcement         |
| `query_builder.py`  | Build safe, scoped SQL queries              |
| `config/roles.json` | Define what each role can access            |
| `config/guardrails.json` | Injection patterns + blocked keywords  |
