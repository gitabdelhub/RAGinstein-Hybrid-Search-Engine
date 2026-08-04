import os
import shutil

from lib.search_utils import load_papers, CACHE_PATH

try:
    import chromadb
    from chromadb.config import Settings
    CHROMA_AVAILABLE = True
except ImportError:
    CHROMA_AVAILABLE = False

try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_AVAILABLE = True
except ImportError:
    SENTENCE_AVAILABLE = False

try:
    import nltk
    nltk.download("punkt",        quiet=True)
    nltk.download("punkt_tab",    quiet=True)
    from nltk.tokenize import sent_tokenize
    NLTK_AVAILABLE = True
except ImportError:
    NLTK_AVAILABLE = False


CHROMA_PATH      = str(CACHE_PATH / "chroma_db")
EMBEDDING_MODEL  = "all-MiniLM-L6-v2"
COLLECTION_NAME  = "papers"


class SemanticSearch:

    def __init__(self):
        self.model      = None
        self.client     = None
        self.collection = None

    def check_available(self) -> None:
        if not CHROMA_AVAILABLE:
            raise RuntimeError("chromadb not installed. Run: uv sync")
        if not SENTENCE_AVAILABLE:
            raise RuntimeError("sentence-transformers not installed. Run: uv sync")

    def load_model(self) -> None:
        self.check_available()
        if self.model is None:
            try:
                self.model = SentenceTransformer(EMBEDDING_MODEL, local_files_only=True)
            except Exception:
                self.model = SentenceTransformer(EMBEDDING_MODEL)

    def get_embedding(self, texts: list[str]) -> list[list[float]]:
        self.load_model()
        return self.model.encode(texts).tolist()

    def get_collection(self):
        if self.collection is None:
            self.client = chromadb.PersistentClient(
                path=CHROMA_PATH,
                settings=Settings(anonymized_telemetry=False),
            )
            self.collection = self.client.get_or_create_collection(
                name=COLLECTION_NAME,
                metadata={"hnsw:space": "cosine"},
            )
        return self.collection

    def chunk_text(self, text: str, max_sentences: int = 4,
                   overlap: int = 1) -> list[str]:
        if not NLTK_AVAILABLE:
            return [text]
        sentences = sent_tokenize(text)
        chunks    = []
        step      = max(1, max_sentences - overlap)
        for i in range(0, len(sentences), step):
            chunk = " ".join(sentences[i : i + max_sentences])
            if chunk:
                chunks.append(chunk)
        return chunks

    def build(self) -> None:
        self.load_model()
        papers = load_papers()

        chunks    = []
        metadatas = []
        ids       = []
        idx       = 0

        for paper in papers:
            text         = f"{paper['title']}. {paper.get('abstract', '')}"
            paper_chunks = self.chunk_text(text)
            authors_str  = "; ".join(paper.get("authors", []))

            for chunk in paper_chunks:
                chunks.append(chunk)
                metadatas.append({
                    "paper_id": paper["id"],
                    "title":    paper.get("title", ""),
                    "authors":  authors_str,
                    "year":     str(paper.get("year", "")),
                    "source":   paper.get("source", ""),
                })
                ids.append(f"{paper['id']}_{idx}")
                idx += 1

        embeddings = self.get_embedding(chunks)

        if os.path.exists(CHROMA_PATH):
            shutil.rmtree(CHROMA_PATH)
        self.collection = None
        self.client     = None

        collection = self.get_collection()

        batch_size = 2000
        for start in range(0, len(chunks), batch_size):
            end = start + batch_size
            collection.add(
                documents  = chunks[start:end],
                metadatas  = metadatas[start:end],
                ids        = ids[start:end],
                embeddings = embeddings[start:end],
            )

        print(f"Embedded {len(chunks)} chunks from {len(papers)} papers.")

    def load(self) -> None:
        try:
            self.get_collection()
            count = self.collection.count()
            if count == 0:
                raise FileNotFoundError("ChromaDB collection is empty.")
        except Exception as e:
            raise FileNotFoundError(f"Semantic index not found: {e}")

    def search(self, query: str, n_results: int = 5) -> list[dict]:
        self.load_model()
        collection = self.get_collection()

        query_vec = self.get_embedding([query])
        raw       = collection.query(
            query_embeddings = query_vec,
            n_results        = min(n_results * 4, collection.count()),
        )

        seen   = set()
        output = []
        for i in range(len(raw["ids"][0])):
            meta     = raw["metadatas"][0][i]
            paper_id = meta["paper_id"]
            if paper_id not in seen:
                seen.add(paper_id)
                output.append({
                    "id":      paper_id,
                    "title":   meta["title"],
                    "authors": meta.get("authors", ""),
                    "year":    meta.get("year", ""),
                    "source":  meta.get("source", ""),
                    "chunk":   raw["documents"][0][i],
                    "score":   round(1.0 - raw["distances"][0][i], 4),
                })
            if len(output) >= n_results:
                break

        return output
