# Reliability-First Knowledge Assistant

A FastAPI + LangGraph knowledge assistant focused on practical RAG failure modes:
- **PII Masking & Restoration:** Masks sensitive tokens (emails, phone numbers, API keys, IDs) before external LLM/cache steps and restores them in the final response.
- **Semantic Caching (Post-Masking):** Checks similarity on sanitized queries to reduce repeated LLM calls and latency.
- **Relevance Grading & Safe Fallback:** Grades retrieved chunks and triggers a safe fallback response instead of guessing when evidence is weak.
- **Observability:** Returns per-request latency, cache hit status, similarity score, fallback flag, and executed graph steps.

## Setup & Run

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env       # add OPENAI_API_KEY
uvicorn app:app --reload --port 8000