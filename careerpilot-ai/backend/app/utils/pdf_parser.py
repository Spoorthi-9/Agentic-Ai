"""
Resume text extraction utilities.

Uses PyMuPDF (fitz) as the primary extractor since it's fast and
handles most modern resume PDFs well, with pdfplumber as a fallback
for PDFs where PyMuPDF returns suspiciously little text (common with
resumes built from certain design tools that flatten text oddly).
"""
from pathlib import Path

import fitz  # PyMuPDF
import pdfplumber
from loguru import logger

MIN_ACCEPTABLE_CHARS = 50


def extract_text_from_pdf(file_path: str) -> str:
    """Extract plain text from a PDF resume, trying PyMuPDF then pdfplumber."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Resume file not found: {file_path}")

    text = _extract_with_pymupdf(path)
    if len(text.strip()) < MIN_ACCEPTABLE_CHARS:
        logger.warning("PyMuPDF extraction too short, falling back to pdfplumber")
        text = _extract_with_pdfplumber(path)

    if len(text.strip()) < MIN_ACCEPTABLE_CHARS:
        raise ValueError(
            "Could not extract readable text from this PDF. "
            "It may be a scanned image without OCR - please upload a text-based PDF."
        )
    return text.strip()


def _extract_with_pymupdf(path: Path) -> str:
    chunks = []
    with fitz.open(str(path)) as doc:
        for page in doc:
            chunks.append(page.get_text())
    return "\n".join(chunks)


def _extract_with_pdfplumber(path: Path) -> str:
    chunks = []
    with pdfplumber.open(str(path)) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text() or ""
            chunks.append(page_text)
    return "\n".join(chunks)
