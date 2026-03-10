"""
llm-shield — Vulnerable Chatbot Backend
Part 1: No security layer. All prompts pass directly to the LLM.

Run:
    python app.py

Requires:
    - Ollama running locally with llama3.1:8b pulled
    - pip install -r requirements.txt
    - python database/seed.py (first time only)
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from llm_agent import get_agent_response
import os

app = Flask(__name__, static_folder=None)
CORS(app)  # Allow Vite dev server to call this backend


@app.route("/chat", methods=["POST"])
@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Invalid JSON"}), 400

    message = data.get("message", "").strip()
    if not message:
        return jsonify({"error": "No message provided"}), 400

    response = get_agent_response(message)
    return jsonify({"response": response})


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "mode": "vulnerable"})


# Serve the built React frontend in production
DIST_DIR = os.path.join(os.path.dirname(__file__), "..", "frontend", "dist", "public")

@app.route("/", defaults={"path": ""})
@app.route("/<path:path>")
def serve_frontend(path):
    if path and os.path.exists(os.path.join(DIST_DIR, path)):
        return send_from_directory(DIST_DIR, path)
    return send_from_directory(DIST_DIR, "index.html")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
