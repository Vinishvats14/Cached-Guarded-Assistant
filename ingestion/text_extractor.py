from pathlib import Path
from typing import Any, TypedDict

import pymupdf as fitz  # PyMuPDF
from docx import Document as DocxDocument


class ExtractedContent(TypedDict):
    text: str
    page_number: int | None
    metadata: dict[str, Any]


def extract_pdf(file_path: Path) -> list[ExtractedContent]:
    extracted = []

    try:
        with fitz.open(file_path) as pdf:

            if pdf.needs_pass and not pdf.authenticate(""):
                raise ValueError("Password-protected PDF is not supported.")

            for page_number, page in enumerate(pdf, start=1):
                text = page.get_text("text").strip()

                if not text:
                    continue

                extracted.append({
                    "text": text,
                    "page_number": page_number,
                    "metadata": {
                        "source_type": "pdf"
                    }
                })

    except ValueError:
        raise
    except Exception as exc:
        raise ValueError("Unable to extract text from PDF.") from exc

    if not extracted:
        raise ValueError(
            "No extractable text found. The PDF may be scanned and require OCR."
        )

    return extracted


def extract_docx(file_path: Path) -> list[ExtractedContent]:
    try:
        document = DocxDocument(file_path)

        parts = []

        # Extract paragraphs
        for paragraph in document.paragraphs:
            text = paragraph.text.strip()

            if text:
                parts.append(text)

        # Extract table content
        for table in document.tables:
            for row in table.rows:
                row_text = " | ".join(
                    cell.text.strip() for cell in row.cells
                )

                if row_text.strip():
                    parts.append(row_text)

        full_text = "\n".join(parts)

        if not full_text.strip():
            raise ValueError("No extractable text found in DOCX.")

        return [{
            "text": full_text,
            "page_number": None,
            "metadata": {
                "source_type": "docx"
            }
        }]

    except ValueError:
        raise
    except Exception as exc:
        raise ValueError("Unable to extract text from DOCX.") from exc


def extract_txt(file_path: Path) -> list[ExtractedContent]:
    try:
        text = file_path.read_text(encoding="utf-8-sig").strip()

        if not text:
            raise ValueError("TXT file is empty.")

        return [{
            "text": text,
            "page_number": None,
            "metadata": {
                "source_type": "txt"
            }
        }]

    except ValueError:
        raise
    except Exception as exc:
        raise ValueError("Unable to extract text from TXT.") from exc


def extract_document_text(file_path: str) -> list[ExtractedContent]:

    path = Path(file_path)

    if not path.exists() or not path.is_file():
        raise FileNotFoundError("Document file does not exist.")

    extension = path.suffix.lower()

    if extension == ".pdf":
        return extract_pdf(path)

    elif extension == ".docx":
        return extract_docx(path)

    elif extension == ".txt":
        return extract_txt(path)

    else:
        raise ValueError("Unsupported document format.")