import os
import time
from typing import Any, Dict, List, TypedDict
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_openai import ChatOpenAI
from langgraph.graph import END, StateGraph
from pydantic import BaseModel, Field

from pii_masker import mask_pii, unmask_pii
from semantic_cache import SemanticCache

load_dotenv()

semantic_cache = SemanticCache(similarity_threshold=0.90, ttl_seconds=3600)

# Sample internal knowledge base (aap iski jagah Chroma / FAISS / pgvector / DB connect kar sakte hain)
SAMPLE_DOCS = [
    {
        "id": "doc_1",
        "topic": "leave",
        "content": "Employees get 18 annual paid leaves and 12 casual/sick leaves per calendar year. Unused leaves up to 5 days can carry forward."
    },
    {
        "id": "doc_2",
        "topic": "refund",
        "content": "Subscription refunds are eligible within 7 days of initial billing if usage is below 10% of quota."
    },
    {
        "id": "doc_3",
        "topic": "security",
        "content": "Never share API keys, passwords, or customer PII in support tickets. Rotate compromised keys immediately."
    },
]


class RelevanceGrade(BaseModel):
    is_relevant: bool = Field(description="True if the document directly helps answer the user's question.")
    reason: str = Field(description="Short reason for the relevance score.")


class AssistantState(TypedDict):
    raw_query: str
    sanitized_query: str
    pii_map: Dict[str, str]
    cache_hit: bool
    cache_similarity: float
    retrieved_docs: List[str]
    relevant_docs: List[str]
    fallback_used: bool
    draft_answer: str
    final_answer: str
    steps_executed: List[str]
    start_time: float
    latency_ms: float



def _get_llm() -> ChatGoogleGenerativeAI | None:
    api_key = os.getenv("GOOGLE_API_KEY")

    if not api_key:
        return None

    return ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        temperature=0,
        google_api_key=api_key
    )


def node_pii_mask(state: AssistantState) -> Dict[str, Any]:
    start = time.perf_counter() if state.get("start_time", 0.0) == 0.0 else state["start_time"]
    sanitized, pii_map = mask_pii(state["raw_query"])
    steps = list(state.get("steps_executed", [])) + ["pii_mask"]
    return {
        "start_time": start,
        "sanitized_query": sanitized,
        "pii_map": pii_map,
        "steps_executed": steps,
    }


def node_cache_lookup(state: AssistantState) -> Dict[str, Any]:
    cached_ans, score = semantic_cache.lookup(state["sanitized_query"])
    steps = list(state.get("steps_executed", [])) + ["semantic_cache_lookup"]
    if cached_ans is not None:
        return {
            "cache_hit": True,
            "cache_similarity": score,
            "draft_answer": cached_ans,
            "steps_executed": steps,
        }
    return {
        "cache_hit": False,
        "cache_similarity": score,
        "steps_executed": steps,
    }


def route_after_cache(state: AssistantState) -> str:
    return "unmask_pii" if state.get("cache_hit") else "retrieve"


def node_retrieve(state: AssistantState) -> Dict[str, Any]:
    q_words = set(state["sanitized_query"].lower().split())
    scored = []
    for doc in SAMPLE_DOCS:
        doc_words = set(doc["content"].lower().split()) | {doc["topic"]}
        overlap = len(q_words & doc_words)
        scored.append((overlap, doc["content"]))
    scored.sort(key=lambda x: x[0], reverse=True)
    top_docs = [content for overlap, content in scored[:2] if overlap > 0]
    if not top_docs:
        top_docs = [SAMPLE_DOCS[0]["content"]]

    steps = list(state.get("steps_executed", [])) + ["retrieve"]
    return {
        "retrieved_docs": top_docs,
        "steps_executed": steps,
    }


def node_grade_docs(state: AssistantState) -> Dict[str, Any]:
    llm = _get_llm()
    relevant: List[str] = []

    if llm is not None:
        grader = llm.with_structured_output(RelevanceGrade)
        for doc in state["retrieved_docs"]:
            verdict = grader.invoke(
                f"Question: {state['sanitized_query']}\nContext Chunk: {doc}\nDoes this chunk help answer the question?"
            )
            if verdict.is_relevant:
                relevant.append(doc)
    else:
        # Local fallback grading without API key
        q_lower = state["sanitized_query"].lower()
        for doc in state["retrieved_docs"]:
            if any(word in doc.lower() for word in q_lower.split() if len(word) > 3):
                relevant.append(doc)

    steps = list(state.get("steps_executed", [])) + ["grade_documents"]
    return {
        "relevant_docs": relevant,
        "steps_executed": steps,
    }


def route_after_grading(state: AssistantState) -> str:
    return "generate_grounded" if len(state.get("relevant_docs", [])) > 0 else "fallback_response"


def node_generate_grounded(state: AssistantState) -> Dict[str, Any]:
    context = "\n- ".join(state["relevant_docs"])
    llm = _get_llm()

    if llm is not None:
        prompt = (
            "Answer the user's question strictly using the verified policy context below. "
            "Do not invent facts outside the context.\n\n"
            f"Verified Context:\n- {context}\n\n"
            f"Question: {state['sanitized_query']}"
        )
        answer = llm.invoke(prompt).content
    else:
        answer = f"Based on verified internal records: {context}"

    semantic_cache.store(state["sanitized_query"], answer)
    steps = list(state.get("steps_executed", [])) + ["generate_grounded"]
    return {
        "draft_answer": answer,
        "fallback_used": False,
        "steps_executed": steps,
    }


def node_fallback_response(state: AssistantState) -> Dict[str, Any]:
    # Hallucination rokne ke liye honest low-confidence / fallback response
    fallback_msg = (
        "I could not find verified internal documentation directly matching this query. "
        "Please clarify the policy/topic or route this request to the relevant team rather than relying on an unverified guess."
    )
    steps = list(state.get("steps_executed", [])) + ["fallback_response"]
    return {
        "draft_answer": fallback_msg,
        "fallback_used": True,
        "steps_executed": steps,
    }


def node_unmask_pii(state: AssistantState) -> Dict[str, Any]:
    restored = unmask_pii(state["draft_answer"], state.get("pii_map", {}))
    elapsed_ms = round((time.perf_counter() - state["start_time"]) * 1000, 2)
    steps = list(state.get("steps_executed", [])) + ["unmask_pii"]
    return {
        "final_answer": restored,
        "latency_ms": elapsed_ms,
        "steps_executed": steps,
    }


def build_assistant_graph():
    workflow = StateGraph(AssistantState)

    workflow.add_node("pii_mask", node_pii_mask)
    workflow.add_node("cache_lookup", node_cache_lookup)
    workflow.add_node("retrieve", node_retrieve)
    workflow.add_node("grade_docs", node_grade_docs)
    workflow.add_node("generate_grounded", node_generate_grounded)
    workflow.add_node("fallback_response", node_fallback_response)
    workflow.add_node("unmask_pii", node_unmask_pii)

    workflow.set_entry_point("pii_mask")
    workflow.add_edge("pii_mask", "cache_lookup")
    workflow.add_conditional_edges(
        "cache_lookup",
        route_after_cache,
        {
            "unmask_pii": "unmask_pii",
            "retrieve": "retrieve",
        },
    )
    workflow.add_edge("retrieve", "grade_docs")
    workflow.add_conditional_edges(
        "grade_docs",
        route_after_grading,
        {
            "generate_grounded": "generate_grounded",
            "fallback_response": "fallback_response",
        },
    )
    workflow.add_edge("generate_grounded", "unmask_pii")
    workflow.add_edge("fallback_response", "unmask_pii")
    workflow.add_edge("unmask_pii", END)

    return workflow.compile()


assistant_app = build_assistant_graph()