"""
pdf_extractor.py
Extracts text content from uploaded PDF files using pdfplumber.
Handles Streamlit UploadedFile objects (bytes-like) and returns raw text.
"""

import pdfplumber
import io


def extract_text_from_pdf(pdf_file) -> str:
    """
    Extract all text from a PDF file.

    Args:
        pdf_file: A file-like object (Streamlit UploadedFile or bytes).

    Returns:
        A string containing all extracted text from every page.

    Raises:
        ValueError: If no text could be extracted (empty or image-only PDF).
    """
    text_pages = []

    # pdfplumber accepts file-like objects, so we wrap bytes in BytesIO if needed
    if isinstance(pdf_file, bytes):
        pdf_file = io.BytesIO(pdf_file)
    elif hasattr(pdf_file, "read") and hasattr(pdf_file, "seek"):
        pdf_file.seek(0)  # Reset cursor to start

    with pdfplumber.open(pdf_file) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text_pages.append(page_text)

    if not text_pages:
        raise ValueError(
            "Could not extract any text from the PDF. "
            "The file may be empty or contain only scanned images (no selectable text)."
        )

    return "\n".join(text_pages)
