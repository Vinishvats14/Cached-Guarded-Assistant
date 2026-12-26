
from sqlalchemy.orm import Session

from database.models import Document
from ingestion.text_extractor import extract_document_text
from ingestion.chunker import create_chunks
from ingestion.embedding_service import generate_embeddings
from retrieval.vector_store import store_chunks


def process_document(db: Session, document: Document) -> int:

    try:
        # Step 1: Extract text
        extracted_data = extract_document_text(document.storage_path)

        # Step 2: Create chunks
        chunks = create_chunks(
            extracted_data=extracted_data,
            document_id=document.id,
            filename=document.filename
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
        document.status = "failed"
        db.commit()
        raise
