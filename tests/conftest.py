import pytest
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "cli"))

from lib.keyword_search import InvertedIndex
from lib.search_utils import CACHE_PATH, PAPERS_PATH, USER_PAPERS_PATH


@pytest.fixture(scope="session")
def setup_test_environment(tmp_path_factory):
    test_cache = tmp_path_factory.mktemp("test_cache")
    
    original_cache = CACHE_PATH
    original_papers = PAPERS_PATH
    original_user_papers = USER_PAPERS_PATH
    
    import lib.search_utils as search_utils
    import lib.keyword_search as keyword_search
    import lib.semantic_search as semantic_search
    
    search_utils.CACHE_PATH = test_cache
    keyword_search.CACHE_PATH = test_cache
    semantic_search.CHROMA_PATH = str(test_cache / "chroma_db")
    
    yield test_cache
    
    search_utils.CACHE_PATH = original_cache
    search_utils.PAPERS_PATH = original_papers
    search_utils.USER_PAPERS_PATH = original_user_papers
    keyword_search.CACHE_PATH = original_cache
    semantic_search.CHROMA_PATH = str(original_cache / "chroma_db")