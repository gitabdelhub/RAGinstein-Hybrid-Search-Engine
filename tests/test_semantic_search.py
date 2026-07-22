import pytest
import os
import sys
from pathlib import Path
from unittest.mock import Mock, patch
import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent / "cli"))

from lib.semantic_search import SemanticSearch


@pytest.fixture
def mock_semantic_search(tmp_path):
    search = SemanticSearch()
    search.CHROMA_PATH = str(tmp_path / "chroma_db")
    
    with patch.object(search, 'load_model'):
        search.model = Mock()
        search.model.encode = Mock(return_value=np.array([[0.1, 0.2, 0.3]]))
    
    return search


def test_chunk_text(mock_semantic_search):
    text = "This is sentence one. This is sentence two. This is sentence three."
    chunks = mock_semantic_search.chunk_text(text, max_sentences=2, overlap=0)
    
    assert len(chunks) >= 1
    assert all(isinstance(c, str) for c in chunks)


def test_get_embedding(mock_semantic_search):
    texts = ["test text"]
    embeddings = mock_semantic_search.get_embedding(texts)
    
    assert len(embeddings) == 1
    assert len(embeddings[0]) == 3


@patch('lib.semantic_search.chromadb')
def test_get_collection(mock_chromadb, mock_semantic_search):
    mock_client = Mock()
    mock_collection = Mock()
    mock_client.get_or_create_collection.return_value = mock_collection
    mock_chromadb.PersistentClient.return_value = mock_client
    
    collection = mock_semantic_search.get_collection()
    
    assert collection is not None
    mock_client.get_or_create_collection.assert_called_once()