<p align="center">
  <img src="RAGinstein_HOMEPAGE.png" alt="RAGinstein" width="800">
</p>

<h1 align="center">RAGinstein</h1>
<p align="center">
  <b>Hybrid search engine over your scientific papers, with citation-backed AI answers.</b><br>
  FastAPI · React · ChromaDB · Sentence-Transformers · Groq
</p>

---

## Overview

RAGinstein retrieves relevant documents from a scientific corpus using **keyword search** (BM25, TF-IDF) fused with **dense semantic search** via Reciprocal Rank Fusion (RRF). A large language model then generates concise answers that cite the source papers inline (`[1]`, `[2]`, …).

It ships with a demo corpus of **58 papers on distributed systems** — consensus, fault tolerance, distributed storage, P2P and stream processing — and accepts your own PDF/TXT documents.

## Features

- **Hybrid retrieval** — BM25 + TF-IDF + ChromaDB semantic search, fused with Reciprocal Rank Fusion
- **RAG with citations** — LLM answers grounded in retrieved sources, in the question's language
- **Document ingestion** — upload PDFs/TXT via the UI, or drop them in `documents/`
- **FastAPI backend** — auto-healing index cache, CORS, serves the React build
- **React + TypeScript frontend** — chat, search and ingestion in a single page

## Tech Stack

Python 3.12 (uv) · FastAPI · ChromaDB · sentence-transformers (all-MiniLM-L6-v2) · NLTK · Groq (llama-3.3-70b) · React + TypeScript (Vite, Tailwind) · Docker

## Quick Start

**Docker**

```bash
docker-compose up --build
# → http://localhost:3000
```

**Manual**

```bash
git clone https://github.com/gitabdelhub/RAGinstein-Hybrid-Search-Engine.git
cd RAGinstein-Hybrid-Search-Engine
uv sync --extra dev
cp .env.example .env        # add your GROQ_API_KEY
uv run uvicorn api:app --host 0.0.0.0 --port 3000
# → http://localhost:3000
```

## CLI

```bash
uv run cli/keyword_search_cli.py bm25 "leader election consensus"
uv run cli/semantic_search_cli.py search "network partition tolerance"
uv run cli/hybrid_search_cli.py rag "What are the main consensus algorithms?"
uv run cli/hybrid_search_cli.py ingest path/to/paper.pdf
```

## Testing

```bash
uv run pytest tests/
```

## Adding your own papers

Upload a PDF/TXT from the web app, or copy files to `documents/` and run `uv run cli/hybrid_search_cli.py ingest-folder`.

## License

MIT