from sqlalchemy import select
from sqlalchemy.orm import Session

from database.models import Document, DocumentChunk


def store_chunks(
    db: Session,
    chunks: list[dict],
    embeddings: list[list[float]]
) -> int:

    if len(chunks) != len(embeddings):
        raise ValueError("Chunks and embeddings count do not match.")

    db_chunks = []

    for chunk, embedding in zip(chunks, embeddings):
        db_chunk = DocumentChunk(
            document_id=chunk["document_id"],
            chunk_index=chunk["chunk_index"],
            content=chunk["content"],
            page_number=chunk["page_number"],
            chunk_metadata=chunk["chunk_metadata"],
            embedding=embedding
        )

        db_chunks.append(db_chunk)

    try:
        db.add_all(db_chunks)
        db.commit()
        return len(db_chunks)

    except Exception:
        db.rollback()
        raise

from pathlib import Path

def search_similar_chunks(
    db: Session,
    query_embedding: list[float],
    top_k: int = 5,
    document_id: int | None = None,
    similarity_threshold: float = 0.50
) -> list[dict]:

    # Cosine distance between query and stored embeddings
    distance = DocumentChunk.embedding.cosine_distance(query_embedding)
    # Build similarity search query
    stmt = (
        select(
            DocumentChunk,
            Document.storage_path,
            Document.document_metadata,
            distance.label("distance"),
        )
        .join(Document, Document.id == DocumentChunk.document_id)
        .where(distance <= (1 - similarity_threshold))
    )

    # Optional: search within one specific document
    if document_id is not None:
        stmt = stmt.where(DocumentChunk.document_id == document_id)

    stmt = stmt.order_by(distance).limit(top_k)

    results = db.execute(stmt).all()

    retrieved_chunks = []

    for chunk, storage_path, doc_metadata, distance_score in results:
        metadata = doc_metadata or {}
        filename = metadata.get("filename") or (
            Path(storage_path).name if storage_path else f"document-{chunk.document_id}"
        )
        retrieved_chunks.append({
            "document_id": chunk.document_id,
            "filename": filename,
            "chunk_index": chunk.chunk_index,
            "content": chunk.content,
            "page_number": chunk.page_number,
            "metadata": chunk.chunk_metadata,
            "similarity": round(1 - float(distance_score), 4),
        })

    return retrieved_chunks