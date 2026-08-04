import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "cli"))

from lib.pdf_parser import parse_txt, _guess_title, _slugify


def test_parse_txt(tmp_path):
    f = tmp_path / "paper.txt"
    f.write_text("A Nice Paper Title\n\nSome abstract text for the paper.\n", encoding="utf-8")
    paper = parse_txt(f)
    assert paper["title"] == "A Nice Paper Title"
    assert paper["source"] == "paper.txt"
    assert "Some abstract text" in paper["abstract"]
    assert paper["id"].startswith("user_a_nice_paper_title")


def test_parse_txt_keeps_full_content(tmp_path):
    f = tmp_path / "book.txt"
    f.write_text("Chapter One\n\n" + "Sentence " * 5000, encoding="utf-8")
    paper = parse_txt(f)
    assert len(paper["abstract"]) > 10000


def test_guess_title_uses_filename_fallback():
    assert _guess_title([], "my great book @freecodecs") == "my great book"
    assert _guess_title([], "Untitled") == "Untitled"


def test_guess_title_prefers_readable_first_line():
    lines = ["A Very Long Cover Page Line " * 20, "Chapter One: Introduction"]
    assert _guess_title(lines, "fallback") == "Chapter One: Introduction"


def test_guess_title_skips_author_name():
    lines = ["Martin Kleppmann", "AND MAINTAINABLE SYSTEMS", "Designing Data-Intensive Applications", "The Big Ideas Behind Reliable, Scalable,"]
    assert _guess_title(lines, "fallback") == "Designing Data-Intensive Applications"


def test_slugify():
    assert _slugify("Designing Data-Intensive Applications") == "designing_dataintensive_applications"
