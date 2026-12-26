
from langchain_text_splitters import RecursiveCharacterTextSplitter
from typing import Any


text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=800,
    chunk_overlap=120,
    separators=["\n\n", "\n", ". ", " ", ""]
)


def create_chunks(
    extracted_data: list[dict[str, Any]],
    document_id: int,
    filename: str
) -> list[dict[str, Any]]:

    chunks = []
    chunk_index = 0

    for page_data in extracted_data:
        text = page_data["text"]

        # Split extracted text into smaller chunks
        page_chunks = text_splitter.split_text(text)

        for chunk in page_chunks:
            chunks.append({
                "document_id": document_id,
                "chunk_index": chunk_index,
                "content": chunk,
                "page_number": page_data["page_number"],
                "chunk_metadata": {
                    "filename": filename,
                    "source_type": page_data["metadata"]["source_type"]
                }
            })

            chunk_index += 1

    return chunks
