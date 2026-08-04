"""
pdf_parser.py
-------------
Extracts text from PDF and plain-text files and converts them into
paper-compatible dicts that can be added to the index.
"""

import re
import uuid
from pathlib import Path

MAX_TEXT_CHARS = 2_000_000  # safety cap — no realistic document exceeds this
MAX_TITLE_CHARS = 120


def _slugify(text: str) -> str:
    """Create a short, filesystem-safe ID from a title."""
    text = re.sub(r"[^a-zA-Z0-9 ]", "", text).strip().lower()
    return re.sub(r"\s+", "_", text)[:40]


def _guess_title(lines: list[str], fallback: str) -> str:
    """Pick a readable title for a document.

    Priority: a readable cleaned file name (users usually name files after
    the real title), then the first plausible line from the text. Cover
    noise (author names, all-caps subtitles, publisher data) is skipped.
    """
    stem = re.sub(r"\s*@\w+\s*$", "", fallback).strip()
    if (3 <= len(stem.split()) <= 10
            and stem[0].isupper() and not stem.isupper()):
        return stem[:MAX_TITLE_CHARS]

    for line in lines:
        line = line.strip()
        words = line.split()
        if not 3 <= len(words) <= 10:
            continue
        if len(line) > MAX_TITLE_CHARS:
            continue
        if not line[0].isupper():
            continue
        if line.isupper():
            continue
        if any(ch in line for ch in ",;()"):
            continue
        return line
    return stem[:MAX_TITLE_CHARS] or "Untitled"


def parse_pdf(file_path: str | Path) -> dict:
    """Parse a PDF file and return a paper dict with its full text."""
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

    full_text = "\n\n".join(pages)[:MAX_TEXT_CHARS]

    lines   = [l.strip() for l in full_text.splitlines() if l.strip()]
    title   = _guess_title(lines, path.stem)
    paper_id = f"user_{_slugify(title)}_{uuid.uuid4().hex[:6]}"

    return {
        "id":       paper_id,
        "title":    title,
        "authors":  [],
        "year":     "",
        "source":   path.name,
        "abstract": full_text,
    }


def parse_txt(file_path: str | Path) -> dict:
    """Parse a plain-text file and return a paper dict with its full text."""
    path = Path(file_path)
    text = path.read_text(encoding="utf-8", errors="replace")[:MAX_TEXT_CHARS]

    lines    = [l.strip() for l in text.splitlines() if l.strip()]
    title    = _guess_title(lines, path.stem)
    paper_id = f"user_{_slugify(title)}_{uuid.uuid4().hex[:6]}"

    return {
        "id":       paper_id,
        "title":    title,
        "authors":  [],
        "year":     "",
        "source":   path.name,
        "abstract": text,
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
