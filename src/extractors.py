"""
extractors.py - PDF content extraction strategies.

Three extraction methods are provided:

  simple   - pdfplumber plain-text extraction (fast, always available)
  docling  - AI-powered Markdown extraction with semantic chunking (requires docling)
  raw      - PDF pages rendered as base64 PNG images (requires PyMuPDF / fitz)
"""

from __future__ import annotations

import base64
import os
import sys
from typing import List, Tuple

try:
    import pdfplumber
except ImportError as exc:
    print(f"Error: Required package not installed: {exc}")
    print("Install with: pip install -r requirements.txt")
    sys.exit(1)

try:
    from docling.document_converter import DocumentConverter, PdfFormatOption
    from docling.datamodel.base_models import InputFormat
    from docling.datamodel.pipeline_options import PdfPipelineOptions
    from langchain_text_splitters import MarkdownTextSplitter
    DOCLING_AVAILABLE = True
except ImportError:
    DOCLING_AVAILABLE = False

try:
    import fitz  # PyMuPDF
    PYMUPDF_AVAILABLE = True
except ImportError:
    PYMUPDF_AVAILABLE = False


def extract_text_simple(pdf_path: str) -> str:
    """
    Extract plain text from *pdf_path* using pdfplumber.

    This is the fastest method and does not require any optional dependencies.
    Text layout is preserved page-by-page but structural elements (tables,
    column boundaries) may not be perfectly represented.

    Returns:
        Full document text with pages separated by blank lines.
    """
    _validate_pdf_path(pdf_path)
    text_pages: List[str] = []
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_pages.append(page_text)
    except Exception as exc:
        raise ValueError(f"pdfplumber could not read '{pdf_path}': {exc}") from exc
    return "\n\n".join(text_pages)


def extract_text_docling(pdf_path: str) -> Tuple[str, List[str]]:
    """
    Extract structured Markdown from *pdf_path* using Docling, then split it
    into semantically coherent chunks with LangChain's MarkdownTextSplitter.

    Process
    -------
    1. Docling converts the PDF to Markdown, preserving tables, headers, and
       list hierarchies.
    2. MarkdownTextSplitter creates semantic chunks (tables are kept intact).

    Returns:
        (full_markdown_text, semantic_chunks)

    Raises:
        ImportError  – if Docling / LangChain are not installed.
        ValueError   – if Docling fails to process the file.
    """
    if not DOCLING_AVAILABLE:
        raise ImportError(
            "Docling is not installed. "
            "Install with: pip install docling langchain langchain-text-splitters"
        )
    _validate_pdf_path(pdf_path)
    try:
        print("   Using Docling AI to extract structured content...")
        pipeline_options = PdfPipelineOptions()
        pipeline_options.do_ocr = False  # skip OCR to avoid model-download timeouts

        converter = DocumentConverter(
            format_options={
                InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options)
            }
        )
        result = converter.convert(pdf_path)
        markdown_text: str = result.document.export_to_markdown()

        print("   Creating semantic chunks (tables kept intact)...")
        splitter = MarkdownTextSplitter(chunk_size=1000, chunk_overlap=200)
        chunks = splitter.split_text(markdown_text)

        print(f"   Extracted {len(chunks)} semantic chunks from {len(markdown_text):,} characters")
        return markdown_text, chunks

    except Exception as exc:
        raise ValueError(f"Docling extraction failed for '{pdf_path}': {exc}") from exc


def extract_pdf_as_images(pdf_path: str, max_pages: int = 10) -> List[str]:
    """
    Render each page of *pdf_path* as a base64-encoded PNG.

    Pages are passed directly to vision-capable models without any text
    extraction, allowing the model to perceive the document visually (including
    charts, diagrams, and complex layouts).

    Args:
        pdf_path:  Path to the PDF file.
        max_pages: Maximum number of pages to render (default 10).

    Returns:
        List of base64-encoded PNG strings, one per page.

    Raises:
        ImportError – if PyMuPDF is not installed.
        ValueError  – if rendering fails.
    """
    if not PYMUPDF_AVAILABLE:
        raise ImportError(
            "PyMuPDF is not installed. Install with: pip install pymupdf"
        )
    _validate_pdf_path(pdf_path)
    try:
        doc = fitz.open(pdf_path)
        total_pages = len(doc)
        pages_to_render = min(total_pages, max_pages)

        if total_pages > max_pages:
            print(f"   PDF has {total_pages} pages; sending first {max_pages} only.")

        images: List[str] = []
        for page_num in range(pages_to_render):
            page = doc[page_num]
            # 2x zoom -> ~150 dpi: good balance of quality vs. token cost
            pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
            images.append(base64.b64encode(pix.tobytes("png")).decode("utf-8"))

        doc.close()
        print(f"   Rendered {len(images)} page(s) as images")
        return images

    except Exception as exc:
        raise ValueError(f"Could not render '{pdf_path}' as images: {exc}") from exc


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _validate_pdf_path(pdf_path: str) -> None:
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")
    if not pdf_path.lower().endswith(".pdf"):
        raise ValueError(f"File does not have a .pdf extension: {pdf_path}")
