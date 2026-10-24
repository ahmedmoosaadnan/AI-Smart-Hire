"""Safe PDF, DOCX and TXT resume text extraction and RAG chunking."""
from __future__ import annotations
import io
import re
from pathlib import Path

MAX_FILE_BYTES = 10 * 1024 * 1024
SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt"}

class ResumeParseError(ValueError):
    """Invalid/unsupported CV error."""

def clean_text(text: str) -> str:
    text = text.replace("\x00", " ").replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n[ \t]*\n{2,}", "\n\n", text)
    return text.strip()

def extract_resume_text(content: bytes, filename: str) -> str:
    extension = Path(filename).suffix.lower()
    if extension not in SUPPORTED_EXTENSIONS:
        raise ResumeParseError("Upload a PDF, DOCX, or TXT resume.")
    if not content:
        raise ResumeParseError("Resume file is empty.")
    if len(content) > MAX_FILE_BYTES:
        raise ResumeParseError("File size exceeds 10 MB.")
    try:
        if extension == ".pdf":
            import pymupdf
            if not content.startswith(b"%PDF-"):
                raise ResumeParseError("Not a valid PDF.")
            with pymupdf.open(stream=content, filetype="pdf") as doc:
                if doc.needs_pass:
                    raise ResumeParseError("Password-protected PDFs are not supported.")
                text = "\n".join(page.get_text("text") for page in doc)
        elif extension == ".docx":
            from docx import Document
            doc = Document(io.BytesIO(content))
            paragraphs = [p.text for p in doc.paragraphs]
            for table in doc.tables:
                paragraphs.extend(" | ".join(cell.text for cell in row.cells) for row in table.rows)
            text = "\n".join(paragraphs)
        else:
            text = content.decode("utf-8-sig", errors="replace")
    except ResumeParseError:
        raise
    except Exception as exc:
        raise ResumeParseError("Cannot read the resume file.") from exc
    result = clean_text(text)
    if not result:
        raise ResumeParseError("No selectable text detected. Scanned PDFs need OCR.")
    return result

def chunk_resume(text: str, chunk_size: int = 800, overlap: int = 120) -> list[str]:
    text = clean_text(text)
    if not text:
        return []
    if chunk_size < 100 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("Use chunk_size >= 100 and 0 <= overlap < chunk_size.")
    result = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        if end < len(text):
            split = text.rfind(" ", start + chunk_size // 2, end)
            if split > start:
                end = split
        result.append(text[start:end].strip())
        if end == len(text):
            break
        start = max(start + 1, end - overlap)
    return [chunk for chunk in result if chunk]
