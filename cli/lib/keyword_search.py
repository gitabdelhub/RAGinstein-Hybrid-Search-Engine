import os
import math
import string
import pickle
from collections import defaultdict, Counter

from nltk.stem import PorterStemmer

from lib.search_utils import load_papers, load_stopwords, CACHE_PATH


stemmer = PorterStemmer()


def clean_text(text: str) -> str:
    return text.lower().translate(str.maketrans("", "", string.punctuation))


def tokenize_text(text: str) -> list[str]:
    stopwords = load_stopwords()
    tokens = []
    for tok in clean_text(text).split():
        tok = tok.strip()
        if tok and tok not in stopwords:
            tokens.append(stemmer.stem(tok))
    return tokens


class InvertedIndex:
    INDEX_FILE  = "index.pkl"
    DOCMAP_FILE = "docmap.pkl"

    def __init__(self):
        self.index: defaultdict[str, set] = defaultdict(set)
        self.docmap: dict = {}
        self.doc_lengths: dict = {}
        self.token_counts: dict = {}
        self.avgdl: float = 0.0
        self._index_path = CACHE_PATH / self.INDEX_FILE

    def build(self) -> None:
        papers = load_papers()
        total_terms = 0

        for paper in papers:
            doc_id = paper["id"]
            text   = _paper_to_text(paper)
            tokens = tokenize_text(text)

            self.doc_lengths[doc_id] = len(tokens)
            self.token_counts[doc_id] = Counter(tokens)
            total_terms += len(tokens)
            self.docmap[doc_id] = paper

            for token in set(tokens):
                self.index[token].add(doc_id)

        self.avgdl = total_terms / len(papers) if papers else 1.0

    def save(self) -> None:
        os.makedirs(CACHE_PATH, exist_ok=True)
        with open(self._index_path, "wb") as f:
            pickle.dump({
                "index":        dict(self.index),
                "docmap":       self.docmap,
                "doc_lengths":  self.doc_lengths,
                "token_counts": self.token_counts,
                "avgdl":        self.avgdl,
            }, f)

    def load(self) -> None:
        if not self._index_path.exists():
            raise FileNotFoundError("Keyword index not found. Run 'build' first.")
        with open(self._index_path, "rb") as f:
            data = pickle.load(f)
        self.index       = defaultdict(set, data["index"])
        self.docmap      = data["docmap"]
        self.doc_lengths = data["doc_lengths"]
        self.token_counts = data.get("token_counts", {})
        self.avgdl       = data["avgdl"]


def bm25_score(tf: int, doc_len: int, avgdl: float,
               df: int, N: int, k1: float = 1.5, b: float = 0.75) -> float:
    idf     = math.log((N - df + 0.5) / (df + 0.5) + 1.0)
    tf_norm = (tf * (k1 + 1)) / (tf + k1 * (1 - b + b * doc_len / avgdl))
    return idf * tf_norm


def tfidf_score(tf: int, df: int, N: int) -> float:
    if df == 0:
        return 0.0
    return tf * math.log(N / df)


def build_command() -> None:
    idx = InvertedIndex()
    idx.build()
    idx.save()
    n_docs  = len(idx.docmap)
    n_terms = len(idx.index)
    print(f"Index built: {n_docs} documents, {n_terms} unique terms.")


def search_command(query: str, n_results: int = 5) -> list[dict]:
    idx = InvertedIndex()
    try:
        idx.load()
    except FileNotFoundError as e:
        print(e)
        return []

    return _run_bm25(idx, query, n_results)


def _run_bm25(idx: InvertedIndex, query: str, n_results: int) -> list[dict]:
    query_tokens = tokenize_text(query)
    if not query_tokens:
        return []

    N      = len(idx.docmap)
    scores: defaultdict[str, float] = defaultdict(float)

    for token in query_tokens:
        if token not in idx.index:
            continue
        df = len(idx.index[token])
        for doc_id in idx.index[token]:
            tf     = _token_counts(idx, doc_id).get(token, 0)
            scores[doc_id] += bm25_score(tf, idx.doc_lengths[doc_id], idx.avgdl, df, N)

    return _format_results(idx, scores, n_results, method="bm25")


class TFIDFSearch:
    def __init__(self):
        self.idx = InvertedIndex()

    def load(self) -> None:
        self.idx.load()

    def search(self, query: str, n_results: int = 5) -> list[dict]:
        query_tokens = tokenize_text(query)
        if not query_tokens:
            return []

        N      = len(self.idx.docmap)
        scores: defaultdict[str, float] = defaultdict(float)

        for token in query_tokens:
            if token not in self.idx.index:
                continue
            df = len(self.idx.index[token])
            for doc_id in self.idx.index[token]:
                tf     = _token_counts(self.idx, doc_id).get(token, 0)
                scores[doc_id] += tfidf_score(tf, df, N)

        return _format_results(self.idx, scores, n_results, method="tfidf")


def _paper_to_text(paper: dict) -> str:
    authors = ", ".join(paper.get("authors", []))
    return f"{paper.get('title', '')} {authors} {paper.get('abstract', '')}"


def _token_counts(idx: InvertedIndex, doc_id: str) -> Counter:
    counts = idx.token_counts.get(doc_id)
    if counts is None:
        counts = Counter(tokenize_text(_paper_to_text(idx.docmap[doc_id])))
    return counts


def _format_results(idx: InvertedIndex, scores: dict,
                    n_results: int, method: str) -> list[dict]:
    sorted_docs = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    results = []
    for doc_id, score in sorted_docs[:n_results]:
        paper = idx.docmap[doc_id]
        results.append({
            "id":      doc_id,
            "title":   paper.get("title", ""),
            "authors": paper.get("authors", []),
            "year":    paper.get("year", ""),
            "source":  paper.get("source", ""),
            "abstract": paper.get("abstract", ""),
            "score":   round(score, 4),
            "method":  method,
        })
    return results
