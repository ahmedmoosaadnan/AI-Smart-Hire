"""Tests with in-memory synthetic PDF/DOCX files; no private CV data."""
import io
import unittest

import pymupdf
from docx import Document
from app.services.ai import extract_resume_text


class DocumentParsingTests(unittest.TestCase):
    def test_real_pdf_resume(self):
        doc = pymupdf.open()
        page = doc.new_page()
        page.insert_text((72, 72), "Python FastAPI PostgreSQL")
        raw = doc.tobytes()
        doc.close()
        text = extract_resume_text(raw, "synthetic-resume.pdf")
        self.assertIn("FastAPI", text)
        self.assertIn("PostgreSQL", text)

    def test_real_docx_resume(self):
        doc = Document()
        doc.add_heading("Synthetic CV", level=1)
        doc.add_paragraph("Python FastAPI PostgreSQL Docker")
        buffer = io.BytesIO()
        doc.save(buffer)
        text = extract_resume_text(buffer.getvalue(), "synthetic-resume.docx")
        self.assertIn("FastAPI", text)
        self.assertIn("Docker", text)


if __name__ == "__main__":
    unittest.main()
