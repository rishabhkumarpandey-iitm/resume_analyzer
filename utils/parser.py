"""PDF text extraction helpers."""

import re

import fitz


class PDFTextExtractionError(ValueError):
    """Raised when a PDF does not contain extractable text."""


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract and normalize text from PDF bytes without writing to disk."""
    with fitz.open(stream=file_bytes, filetype="pdf") as document:
        extracted_text = "\n".join(page.get_text("text") for page in document)

    normalized_text = re.sub(r"\s+", " ", extracted_text).strip()
    if not normalized_text:
        raise PDFTextExtractionError(
            "No selectable text was found in the PDF. It may be scanned or image-only."
        )
    return normalized_text
