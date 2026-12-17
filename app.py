from fastapi import FastAPI
from pydantic import BaseModel, Field

from graph_pipeline import assistant_app, semantic_cache

app = FastAPI(title="Reliability-First Knowledge Assistant")


class AskRequest(BaseModel):
    query: str = Field(..., min_length=1, description="User question")


@app.post("/ask")
def ask_knowledge_assistant(payload: AskRequest):
    initial_state = {
        "raw_query": payload.query,
        "sanitized_query": "",
        "pii_map": {},
        "cache_hit": False,
        "cache_similarity": 0.0,
        "retrieved_docs": [],
        "relevant_docs": [],
        "fallback_used": False,
        "draft_answer": "",
        "final_answer": "",
        "steps_executed": [],
        "start_time": 0.0,
        "latency_ms": 0.0,
    }

    result = assistant_app.invoke(initial_state)

    return {
        "answer": result["final_answer"],
        "observability": {
            "latency_ms": result["latency_ms"],
            "cache_hit": result["cache_hit"],
            "cache_similarity": result["cache_similarity"],
            "fallback_used": result["fallback_used"],
            "pii_masked_count": len(result["pii_map"]),
            "sanitized_query_used": result["sanitized_query"],
            "relevant_chunks_count": len(result["relevant_docs"]),
            "steps_executed": result["steps_executed"],
        },
    }


@app.get("/metrics")
def get_cache_metrics():
    return semantic_cache.stats()