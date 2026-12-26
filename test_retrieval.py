
from database.connection import SessionLocal
from ingestion.embedding_service import generate_embedding
from retrieval.vector_store import search_similar_chunks


query = "How many annual leaves do employees get?"

# Generate embedding for the user query
query_embedding = generate_embedding(query)

db = SessionLocal()

try:
    results = search_similar_chunks(
        db=db,
        query_embedding=query_embedding,
        top_k=5
    )

    for result in results:
        print("\nFilename:", result["filename"])
        print("Page:", result["page_number"])
        print("Similarity:", result["similarity"])
        print("Content:", result["content"])

finally:
    db.close()
