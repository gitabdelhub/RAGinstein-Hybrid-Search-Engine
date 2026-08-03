# RAGinstein — Hybrid Search Engine for Scientific Papers

> A reusable RAG pipeline combining **BM25**, **TF-IDF**, and **dense vector search** (ChromaDB) to retrieve and answer questions over a scientific paper corpus, with grounded, citation-backed responses.

---

## Overview

RAGinstein is built for researchers who want to query their own collection of scientific papers using state-of-the-art hybrid retrieval. The system fuses keyword-based and semantic search results via **Reciprocal Rank Fusion (RRF)**, then uses an LLM to generate answers that cite the source documents explicitly.

The repository ships with a demo knowledge base of **50 papers on distributed systems** (consensus algorithms, fault tolerance, distributed storage, P2P systems, stream processing). Any researcher can replace or extend this corpus with their own documents.

---

## Architecture

```
User query
    │
    ├── BM25 (InvertedIndex)        keyword matching, TF-normalized
    ├── TF-IDF (TFIDFSearch)        classic TF × log(N/df)
    └── Semantic Search (ChromaDB)  all-MiniLM-L6-v2 embeddings
            │
            └── Reciprocal Rank Fusion (RRF)
                        │
                        └── LLM (Groq / llama3-70b)  →  Answer [1][2][3]
```

---

## Features

| Feature | Description |
|---|---|
| **BM25 search** | Hand-rolled Okapi BM25 with Porter stemmer and custom stopwords |
| **TF-IDF search** | Classic TF × log(N/df) over the same inverted index |
| **Semantic search** | Dense embeddings via `sentence-transformers`, stored in ChromaDB |
| **Hybrid fusion** | Reciprocal Rank Fusion (RRF) combining BM25 and semantic rankings |
| **RAG with citations** | LLM answers with mandatory inline `[1]`, `[2]` citations |
| **BM25 search** | Hand-rolled Okapi BM25 with Porter stemmer and custom stopwords |
| **TF-IDF search** | Classic TF × log(N/df) over the same inverted index |
| **Semantic search** | Dense embeddings via `sentence-transformers`, stored in ChromaDB |
| **Hybrid fusion** | Reciprocal Rank Fusion (RRF) combining BM25 and semantic rankings |
| **RAG with citations** | LLM answers with mandatory inline `[1]`, `[2]` citations |
| **PDF / TXT ingestion** | Upload files or drop them in `documents/` — indexed automatically |
| **React Frontend** | Modern React + TypeScript frontend with dark mode |
| **FastAPI Backend** | Production API with auto-healing BM25/Semantic index cache |
| **CLI** | Full command-line interface for all operations |
| **Docker support** | Containerized deployment with docker-compose |

---

## Tech Stack

- **Python 3.12+** with [uv](https://github.com/astral-sh/uv) for dependency management
- **ChromaDB** — local persistent vector store
- **sentence-transformers** (`all-MiniLM-L6-v2`) — dense embeddings
- **NLTK** — sentence tokenization, Porter stemmer
- **Groq API** — LLM inference (`llama-3.3-70b-versatile`)
- **FastAPI** — REST API backend
- **React + TypeScript** — Modern frontend (Vite, TailwindCSS)
- **pypdf** — PDF text extraction
- **Docker** — Containerization

---

## Quick Start with Docker

```bash
# Build and start all services
docker-compose up --build

# Access the application
# Full Stack App: http://localhost:3000
```

---

## Manual Setup

### 1. Clone and install

```bash
git clone https://github.com/YOUR_USERNAME/RAGinstein.git
cd RAGinstein
uv sync --extra dev
```

### 2. Configure your API key

```bash
cp .env.example .env
# Edit .env and add your GROQ_API_KEY
# Get a free key at https://console.groq.com
```

### 3. Launch the Server

```bash
uv run uvicorn api:app --host 0.0.0.0 --port 3000
```

Then open your browser at **http://localhost:3000**.

---

## CLI Usage

```bash
# BM25 keyword search
uv run cli/keyword_search_cli.py bm25 "consensus leader election"

# TF-IDF search
uv run cli/keyword_search_cli.py tfidf "distributed hash table"

# Semantic search
uv run cli/semantic_search_cli.py search "network partition tolerance"

# Hybrid search (BM25 + semantic, fused via RRF)
uv run cli/hybrid_search_cli.py search "fault tolerant replication"

# RAG — ask a question and get a cited answer
uv run cli/hybrid_search_cli.py rag "What are the main consensus algorithms?"

# Ingest a single PDF
uv run cli/hybrid_search_cli.py ingest path/to/paper.pdf

# Index all files in documents/
uv run cli/hybrid_search_cli.py ingest-folder
```

---

## Testing

```bash
# Run all tests
uv run pytest tests/ -v

# Run with coverage
uv run pytest tests/ --cov=cli --cov-report=html
```

---

## Using Your Own Papers

RAGinstein is designed to be reused with any paper corpus.

**Option A — Upload via React Frontend**
Open the web app, click **Upload** in the navigation bar, and select a PDF or TXT file. The system parses and indexes it automatically.

**Option B — Drop files in `documents/`**
Copy your PDF or TXT files into the `documents/` folder at the project root, then run:
```bash
uv run cli/hybrid_search_cli.py ingest-folder
```

**Option C — Replace the demo corpus**
Edit `data/sample_papers.json` with your own metadata following the same structure:
```json
{
  "papers": [
    {
      "id": "unique-id",
      "title": "Paper Title",
      "authors": ["Author, A.", "Author, B."],
      "year": 2024,
      "source": "Conference / Journal / arXiv ID",
      "abstract": "Full abstract text..."
    }
  ]
}
```
Then restart the server.

---

## Project Structure

```
RAGinstein/
├── cli/
│   ├── lib/
│   │   ├── keyword_search.py    # BM25 + TF-IDF + InvertedIndex
│   │   ├── semantic_search.py   # ChromaDB + sentence-transformers
│   │   ├── hybrid_search.py     # RRF fusion + RAG with citations
│   │   ├── pdf_parser.py        # PDF / TXT extraction
│   │   └── search_utils.py      # Shared paths and loaders
│   ├── keyword_search_cli.py
│   ├── semantic_search_cli.py
│   └── hybrid_search_cli.py
├── data/
│   ├── sample_papers.json       # 58 distributed systems papers (demo)
│   └── stopwords.txt
├── documents/                   # Drop your PDFs here
├── raginstein_frontend/         # React + TypeScript frontend
│   ├── src/
│   │   ├── components/
│   │   └── App.tsx
│   ├── package.json
│   └── vite.config.ts
├── tests/                       # Pytest tests
│   ├── test_keyword_search.py
│   ├── test_semantic_search.py
│   └── test_hybrid_search.py
├── .github/workflows/            # CI/CD
│   └── ci.yml
├── api.py                       # FastAPI backend & static server
├── Dockerfile                   # Backend container
├── docker-compose.yml           # Full stack orchestration
├── pyproject.toml
└── .env.example
```

---

## Demo Knowledge Base

The included corpus covers **50 foundational papers on distributed systems**:

- **Consensus**: Raft, Paxos, EPaxos, Mencius, ZAB, Viewstamped Replication
- **Fault Tolerance**: Byzantine Generals, PBFT, Two-Phase Commit, 3PC
- **Distributed Storage**: GFS, Bigtable, Dynamo, Cassandra, Spanner, FoundationDB, CockroachDB
- **Coordination**: Chubby, ZooKeeper, SWIM gossip, vector clocks, logical clocks
- **Data Processing**: MapReduce, Spark (RDDs), Flink, Pregel, Dremel, MillWheel
- **P2P / DHT**: Chord, Pastry, CAN, Tapestry, consistent hashing
- **Theory**: CAP theorem, linearizability, eventual consistency, CRDTs, isolation levels

---

## License

MIT
