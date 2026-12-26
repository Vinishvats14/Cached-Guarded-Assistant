from ingestion.text_extractor import extract_document_text

file_path = "uploads/dummy.pdf"

extracted_data = extract_document_text(file_path)

for item in extracted_data:
    print("Page:", item["page_number"])
    print("Text:", item["text"])
    print("Metadata:", item["metadata"])
    print("-" * 50)