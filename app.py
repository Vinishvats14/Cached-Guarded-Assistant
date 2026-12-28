from fastapi import BackgroundTasks, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import io
import os
import zipfile
import logging

from pathlib import Path
from uuid import uuid4

from fastapi import (
    UploadFile,
    File,
    HTTPException,
    Depends
)
from ingestion.ingestion_service import process_document
from sqlalchemy.orm import Session

from database.connection import get_db
from database.models import Document
from graph_pipeline import assistant_app, semantic_cache

app = FastAPI(title="Reliability-First Knowledge Assistant")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class SourceReference(BaseModel):
    document_id: int
    filename: str
    page_number: int | None


class AskResponse(BaseModel):
    answer: str
    sources: list[SourceReference] = []
    observability: dict = {}

class AskRequest(BaseModel):
    query: str = Field(..., min_length=1, description="User question")

class DocumentUploadResponse(BaseModel):
    document_id: int
    filename: str
    status: str
    message: str


class DocumentSummary(BaseModel):
    id: int
    filename: str
    content_type: str
    file_size_bytes: int | None
    status: str
    created_at: str

MAX_FILE_SIZE = 20 * 1024 * 1024  # 20 MB

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}

logger = logging.getLogger(__name__)

@app.post(
    "/documents/upload",
    response_model=DocumentUploadResponse
) 
def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    original_filename = Path(
        (file.filename or "").replace("\\", "/")
    ).name

    extension = Path(original_filename).suffix.lower()

    # 1. Validate file extension
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=415,
            detail="Only PDF, DOCX and TXT files are allowed."
        )

    # 2. Check file size
    file.file.seek(0, os.SEEK_END)
    file_size = file.file.tell()
    file.file.seek(0)

    if file_size == 0:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty."
        )

    if file_size > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Maximum file size is 20 MB."
        )

    upload_dir = Path(__file__).resolve().parent / "uploads"
    upload_dir.mkdir(parents=True, exist_ok=True)
    storage_path = upload_dir / f"{uuid4().hex}{extension}"
    content = file.file.read()

    try:
        with storage_path.open("xb") as uploaded_file:
            uploaded_file.write(content)

        document = Document(
            content_type=file.content_type or "application/octet-stream",
            file_size_bytes=file_size,
            storage_path=str(storage_path),
            status="processing",
            document_metadata={"filename": original_filename},
        )
        db.add(document)
        db.commit()
    except Exception as exc:
        db.rollback()
        storage_path.unlink(missing_ok=True)
        logger.exception("Could not persist uploaded document")
        raise HTTPException(
            status_code=500,
            detail="Could not save uploaded document."
        ) from exc

    background_tasks.add_task(process_document, document.id, str(storage_path))

    return DocumentUploadResponse(
        document_id=document.id,
        filename=original_filename,
        status=document.status,
        message="Upload saved; document processing started.",
    )

@app.post("/ask", response_model=AskResponse)
def ask_knowledge_assistant(payload: AskRequest):

    initial_state = {
        "raw_query": payload.query,
        "sanitized_query": "",
        "pii_map": {},
        "cache_hit": False,
        "cache_similarity": 0.0,
        "retrieved_docs": [],
        "relevant_docs": [],
        "sources": [],
        "fallback_used": False,
        "draft_answer": "",
        "final_answer": "",
        "steps_executed": [],
        "start_time": 0.0,
        "latency_ms": 0.0,
    }

    result = assistant_app.invoke(initial_state)

    return AskResponse(
        answer=result["final_answer"],
        sources=result.get("sources", []),
        observability={
            "latency_ms": result["latency_ms"],
            "cache_hit": result["cache_hit"],
            "cache_similarity": result["cache_similarity"],
            "fallback_used": result["fallback_used"],
            "pii_masked_count": len(result["pii_map"]),
            "sanitized_query_used": result["sanitized_query"],
            "relevant_chunks_count": len(result["relevant_docs"]),
            "steps_executed": result["steps_executed"],
        }
    )


@app.get("/documents", response_model=list[DocumentSummary])
def list_documents(db: Session = Depends(get_db)):
    documents = db.query(Document).order_by(Document.created_at.desc()).all()
    results: list[DocumentSummary] = []

    for doc in documents:
        metadata = doc.document_metadata or {}
        filename = metadata.get("filename") or (
            Path(doc.storage_path).name if doc.storage_path else f"document-{doc.id}"
        )
        results.append(
            DocumentSummary(
                id=doc.id,
                filename=filename,
                content_type=doc.content_type,
                file_size_bytes=doc.file_size_bytes,
                status=doc.status,
                created_at=doc.created_at.isoformat() if doc.created_at else "",
            )
        )

    return results


@app.get("/metrics")
def get_cache_metrics():
    return semantic_cache.stats()