
import logging
from pathlib import Path

from database.connection import SessionLocal
from database.models import Document
from ingestion.text_extractor import extract_document_text
from ingestion.chunker import create_chunks
from ingestion.embedding_service import generate_embeddings
from retrieval.vector_store import store_chunks

logger = logging.getLogger(__name__)


def process_document(document_id: int, storage_path: str | None = None) -> int:
    db = SessionLocal()
    document = None

    try:
        document = db.get(Document, document_id)
        if document is None:
            raise ValueError(f"Document {document_id} not found.")

        file_path = storage_path or document.storage_path
        if not file_path:
            raise ValueError(f"Document {document_id} has no storage path.")

        metadata = document.document_metadata or {}
        filename = metadata.get("filename") or Path(file_path).name

        # Step 1: Extract text
        extracted_data = extract_document_text(file_path)

        # Step 2: Create chunks
        chunks = create_chunks(
            extracted_data=extracted_data,
            document_id=document.id,
            filename=filename,
        )

        if not chunks:
            raise ValueError("No text chunks generated.")

        # Step 3: Generate embeddings
        texts = [chunk["content"] for chunk in chunks]
        embeddings = generate_embeddings(texts)

        # Step 4: Store chunks + embeddings
        total_chunks = store_chunks(db, chunks, embeddings)

        # Step 5: Update document status
        document.status = "processed"
        db.commit()

        return total_chunks

    except Exception:
        db.rollback()
        logger.exception("Failed to process document %s", document_id)
        if document is not None:
            document.status = "failed"
            db.commit()
        raise
    finally:
        db.close()
