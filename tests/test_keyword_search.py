import pytest
import os
import sys
from pathlib import Path
from collections import Counter

sys.path.insert(0, str(Path(__file__).parent.parent / "cli"))

from lib.keyword_search import InvertedIndex, bm25_score, tfidf_score, tokenize_text, TFIDFSearch, _paper_to_text


@pytest.fixture
def sample_papers():
    return [
        {
            "id": "paper1",
            "title": "Distributed Systems",
            "authors": ["A. Author", "B. Writer"],
            "year": 2020,
            "abstract": "This paper discusses distributed systems and consensus algorithms."
        },
        {
            "id": "paper2", 
            "title": "Machine Learning",
            "authors": ["C. Researcher"],
            "year": 2021,
            "abstract": "Deep learning models for natural language processing tasks."
        }
    ]


@pytest.fixture
def temp_index(tmp_path, sample_papers):
    index = InvertedIndex()
    index.CACHE_PATH = tmp_path
    
    for paper in sample_papers:
        doc_id = paper["id"]
        text = _paper_to_text(paper)
        tokens = tokenize_text(text)
        
        index.doc_lengths[doc_id] = len(tokens)
        index.token_counts[doc_id] = Counter(tokens)
        index.docmap[doc_id] = paper
        
        for token in set(tokens):
            index.index[token].add(doc_id)
    
    index.avgdl = sum(index.doc_lengths.values()) / len(index.doc_lengths)
    index.save()
    
    return index


def test_tokenize_text():
    tokens = tokenize_text("Distributed systems consensus")
    assert len(tokens) > 0
    assert "distribut" in tokens or "distrib" in tokens


def test_bm25_score():
    score = bm25_score(tf=2, doc_len=100, avgdl=80, df=5, N=100)
    assert score > 0


def test_tfidf_score():
    score = tfidf_score(tf=3, df=10, N=100)
    assert score > 0


def test_inverted_index_build_and_load(temp_index):
    new_index = InvertedIndex()
    new_index.CACHE_PATH = temp_index.CACHE_PATH
    new_index.load()
    
    assert len(new_index.docmap) == 2
    assert "paper1" in new_index.docmap


def test_tfidf_search(temp_index):
    tfidf = TFIDFSearch()
    tfidf.idx.CACHE_PATH = temp_index.CACHE_PATH
    tfidf.load()
    
    results = tfidf.search("distributed systems", n_results=2)
    assert len(results) <= 2
    assert all("title" in r for r in results)