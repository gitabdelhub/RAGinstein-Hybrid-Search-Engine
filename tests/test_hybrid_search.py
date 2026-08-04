import pytest
import os
import sys
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).parent.parent / "cli"))

from lib.hybrid_search import rrf, hybrid_search


def test_rrf():
    ranked_lists = [
        ["doc1", "doc2", "doc3"],
        ["doc2", "doc1", "doc4"]
    ]
    
    results = rrf(ranked_lists, k=60)
    
    assert len(results) > 0
    assert all(isinstance(item, tuple) and len(item) == 2 for item in results)
    assert results[0][1] >= results[1][1]  # Sorted by score descending


@patch('lib.hybrid_search.InvertedIndex')
@patch('lib.hybrid_search.SemanticSearch')
def test_hybrid_search_success(mock_semantic_class, mock_index_class):
    mock_idx = Mock()
    mock_idx.docmap = {
        "doc1": {"title": "Paper 1", "authors": ["A"], "year": 2020, "source": "", "abstract": "Test"},
        "doc2": {"title": "Paper 2", "authors": ["B"], "year": 2021, "source": "", "abstract": "Test"}
    }
    mock_idx.doc_lengths = {"doc1": 50, "doc2": 60}
    mock_idx.token_counts = {"doc1": {"test": 1}, "doc2": {"test": 1}}
    mock_idx.index = {"test": {"doc1", "doc2"}}
    mock_idx.avgdl = 55
    mock_index_class.return_value = mock_idx
    
    mock_sem = Mock()
    mock_sem.search.return_value = [
        {"id": "doc1", "title": "Paper 1", "authors": ["A"], "year": 2020, "source": "", "chunk": "Test"}
    ]
    mock_semantic_class.return_value = mock_sem
    
    results, error = hybrid_search("test query", n_results=2)
    
    assert error is None
    assert len(results) <= 2


@patch('lib.hybrid_search.InvertedIndex')
def test_hybrid_search_index_not_found(mock_index_class):
    mock_idx = Mock()
    mock_idx.load.side_effect = FileNotFoundError("Index not found")
    mock_index_class.return_value = mock_idx
    
    results, error = hybrid_search("test query", n_results=2)
    
    assert error is not None
    assert "not found" in error.lower()