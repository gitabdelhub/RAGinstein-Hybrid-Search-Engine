import json
import os
from pathlib import Path

# Project layout:  lib -> cli -> project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent

DATA_PATH        = PROJECT_ROOT / "data"
PAPERS_PATH      = DATA_PATH / "sample_papers.json"
USER_PAPERS_PATH = DATA_PATH / "user_papers.json"
UPLOADS_PATH     = DATA_PATH / "uploads"
STOPWORDS_PATH   = DATA_PATH / "stopwords.txt"
CACHE_PATH       = PROJECT_ROOT / "cache"


def load_papers() -> list[dict]:
    """Load the built-in sample papers plus any user-uploaded papers."""
    papers = []

    if PAPERS_PATH.exists():
        with open(PAPERS_PATH, "r", encoding="utf-8") as f:
            papers.extend(json.load(f)["papers"])

    if USER_PAPERS_PATH.exists():
        with open(USER_PAPERS_PATH, "r", encoding="utf-8") as f:
            papers.extend(json.load(f)["papers"])

    if not papers:
        raise FileNotFoundError(f"No papers found. Expected: {PAPERS_PATH}")

    return papers


def save_user_papers(new_papers: list[dict]) -> None:
    """Append new papers to the user papers store."""
    existing: list[dict] = []
    if USER_PAPERS_PATH.exists():
        with open(USER_PAPERS_PATH, "r", encoding="utf-8") as f:
            existing = json.load(f)["papers"]

    # Deduplicate by id and by source file name
    existing_ids  = {p["id"] for p in existing}
    existing_srcs = {p.get("source") for p in existing}
    to_add = [p for p in new_papers
              if p["id"] not in existing_ids and p.get("source") not in existing_srcs]
    all_papers = existing + to_add

    os.makedirs(DATA_PATH, exist_ok=True)
    with open(USER_PAPERS_PATH, "w", encoding="utf-8") as f:
        json.dump({"papers": all_papers}, f, ensure_ascii=False, indent=2)


def load_stopwords() -> set[str]:
    if not STOPWORDS_PATH.exists():
        return set()
    with open(STOPWORDS_PATH, "r", encoding="utf-8") as f:
        return set(f.read().splitlines())