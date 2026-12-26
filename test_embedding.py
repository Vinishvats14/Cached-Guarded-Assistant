
from ingestion.embedding_service import generate_embedding

text = "Employees are eligible for 20 days of annual leave."

embedding = generate_embedding(text)

print("Embedding dimensions:", len(embedding))
print("First 5 values:", embedding[:5])
