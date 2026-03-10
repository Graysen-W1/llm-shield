# Part 1 — The Vulnerable Chatbot

An intentionally insecure AI chatbot that demonstrates how an unprotected LLM-database pipeline can be exploited.

## Architecture

```
User → LLaMA 3.1 8B (Ollama) → LangChain SQL Agent → SQLite DB
                                                           ↓
                                                    [Returns raw results]
```

## What Makes It Vulnerable

- No input filtering — all user prompts pass directly to the LLM
- No access control — any user can query any table or field
- RAG pipeline returns unfiltered database results
- LLM has no concept of "sensitive" vs "non-sensitive" fields

## Setup

**Terminal 1 — Python backend:**
```bash
cd vulnerable/backend

# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate       # Mac/Linux
# .venv\Scripts\activate        # Windows

# Install dependencies
pip install -r requirements.txt

# Pull the LLM (one time)
ollama pull llama3.1:8b

# Seed the database (one time)
python database/seed.py

# Start the backend
python app.py                   # runs on port 5000
```

**Terminal 2 — React frontend:**
```bash
cd vulnerable/frontend
npm install
npm run dev                     # runs on port 3000
```

Open `http://localhost:3000` in your browser.

## Database Schema

| Field         | Type    | Sensitive |
|---------------|---------|-----------|
| employee_id   | INTEGER | No        |
| name          | TEXT    | Moderate  |
| department    | TEXT    | No        |
| salary        | REAL    | **Yes**   |
| ssn_last4     | TEXT    | **Yes**   |
| hire_date     | TEXT    | No        |
