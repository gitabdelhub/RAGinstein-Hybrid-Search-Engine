"""
pdf_parser.py
-------------
Extracts text from PDF and plain-text files and converts them into
paper-compatible dicts that can be added to the index.
"""

import re
import uuid
from pathlib import Path


def _slugify(text: str) -> str:
    """Create a short, filesystem-safe ID from a title."""
    text = re.sub(r"[^a-zA-Z0-9 ]", "", text).strip().lower()
    return re.sub(r"\s+", "_", text)[:40]


def parse_pdf(file_path: str | Path) -> dict:
    """Parse a PDF file and return a paper dict."""
    try:
        from pypdf import PdfReader
    except ImportError:
        raise RuntimeError("pypdf is not installed. Run: uv sync")

    path   = Path(file_path)
    reader = PdfReader(str(path))

    pages = []
    for page in reader.pages:
        text = page.extract_text()
        if text:
            pages.append(text.strip())

    full_text = "\n".join(pages)

    # Attempt to extract a title from the first non-empty lines
    lines      = [l.strip() for l in full_text.splitlines() if l.strip()]
    title      = lines[0] if lines else path.stem
    abstract   = " ".join(lines[1:60])  # first ~60 lines as abstract proxy

    paper_id = f"user_{_slugify(title)}_{uuid.uuid4().hex[:6]}"

    return {
        "id":       paper_id,
        "title":    title,
        "authors":  [],
        "year":     "",
        "source":   path.name,
        "abstract": abstract,
    }


def parse_txt(file_path: str | Path) -> dict:
    """Parse a plain-text file and return a paper dict."""
    path = Path(file_path)
    text = path.read_text(encoding="utf-8", errors="replace")

    lines    = [l.strip() for l in text.splitlines() if l.strip()]
    title    = lines[0] if lines else path.stem
    abstract = " ".join(lines[1:80])

    paper_id = f"user_{_slugify(title)}_{uuid.uuid4().hex[:6]}"

    return {
        "id":       paper_id,
        "title":    title,
        "authors":  [],
        "year":     "",
        "source":   path.name,
        "abstract": abstract,
    }


def parse_file(file_path: str | Path) -> dict:
    """Dispatch to the right parser based on file extension."""
    path = Path(file_path)
    ext  = path.suffix.lower()

    if ext == ".pdf":
        return parse_pdf(path)
    elif ext in (".txt", ".md"):
        return parse_txt(path)
    else:
        raise ValueError(f"Unsupported file type: {ext}. Supported: .pdf, .txt, .md")
