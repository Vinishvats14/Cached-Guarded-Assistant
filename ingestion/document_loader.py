from pathlib import Path

import pymupdf as fitz
from docx import Document as WordDocument


def load_document_pages(storage_path: str) -> list[tuple[int | None, str]]:
	path = Path(storage_path)
	extension = path.suffix.lower()

	if extension == ".pdf":
		with fitz.open(path) as pdf:
			return [
				(page_number, page.get_text())
				for page_number, page in enumerate(pdf, start=1)
			]

	if extension == ".docx":
		document = WordDocument(path)
		text = "\n".join(
			paragraph.text
			for paragraph in document.paragraphs
			if paragraph.text.strip()
		)
		return [(None, text)]

	if extension == ".txt":
		return [(None, path.read_text(encoding="utf-8", errors="replace"))]

	raise ValueError(f"Unsupported document type: {extension}")
