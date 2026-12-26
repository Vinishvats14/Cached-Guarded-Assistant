import logging

from database.connection import SessionLocal
from database.models import Document, DocumentChunk
from ingestion.chunker import create_chunks
from ingestion.document_loader import load_document_pages
from ingestion.embedding_service import generate_embeddings

logger = logging.getLogger(__name__)


def index_document(document_id: int, storage_path: str) -> None:
    db = SessionLocal()

    try:
        document = db.get(Document, document_id)
        if document is None:
            return

        pages = load_document_pages(storage_path)
        chunks = create_chunks(pages)
        if not chunks:
            raise ValueError("No extractable text found in uploaded document")

        embeddings = generate_embeddings([content for _, _, content in chunks])
        db.add_all([
            DocumentChunk(
                document_id=document_id,
                chunk_index=chunk_index,
                page_number=page_number,
                content=content,
                chunk_metadata={},
                embedding=embedding,
            )
            for (chunk_index, page_number, content), embedding
            in zip(chunks, embeddings)
        ])
        document.status = "ready"
        db.commit()
    except Exception:
        db.rollback()
        logger.exception("Indexing failed for document %s", document_id)
        try:
            document = db.get(Document, document_id)
            if document is not None:
                document.status = "failed"
                db.commit()
        except Exception:
            db.rollback()
            logger.exception("Could not mark document %s as failed", document_id)
    finally:
        db.close()