
from ingestion.text_extractor import extract_document_text
from ingestion.chunker import create_chunks

file_path = "uploads/dummy.pdf"

# Step 1: Extract text
extracted_data = extract_document_text(file_path)

# Step 2: Create chunks
chunks = create_chunks(
    extracted_data=extracted_data,
    document_id=1,
    filename="dummy.pdf"
)

# Step 3: Inspect chunks
print("Total chunks:", len(chunks))

for chunk in chunks:
    print("\nChunk Index:", chunk["chunk_index"])
    print("Page:", chunk["page_number"])
    print("Content:", chunk["content"])
    print("Metadata:", chunk["chunk_metadata"])
