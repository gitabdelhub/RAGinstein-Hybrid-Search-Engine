# 🧠 RAGinstein: Hybrid Search Engine

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![Gemini](https://img.shields.io/badge/LLM-Gemini%201.5-orange.svg)](https://ai.google.dev/)
[![VectorDB](https://img.shields.io/badge/VectorDB-ChromaDB-green.svg)](https://www.trychroma.com/)

**RAGinstein** is a custom-built Retrieval-Augmented Generation system designed for scientific paper analysis. Unlike standard RAG wrappers, it implements a **Hybrid Search** architecture from scratch, combining traditional information retrieval (BM25) with modern semantic embeddings.

---

## 🏗️ System Architecture

[PLACE YOUR ARCHITECTURE DIAGRAM HERE]

The pipeline follows a multi-stage process:

1. **Document Ingestion:** PDF parsing and recursive character chunking.
2. **Hybrid Indexing:**
   - **Sparse Index:** Custom Inverted Index using **BM25** ranking.
   - **Dense Index:** Vector embeddings stored in **ChromaDB**.
3. **Re-Ranking:** Fusion of results using **Reciprocal Rank Fusion (RRF)**.
4. **Grounded Generation:** Context injection into **Gemini 1.5** for hallucination-free answers.

---

## 🚀 Key Technical Features

- **Custom BM25 Implementation:** Built from scratch to handle term frequency saturation and document length normalization.
- **Multimodal Capabilities:** Support for retrieving information from charts and figures using CLIP-style embeddings.
- **Advanced Chunking:** Implements semantic overlapping to maintain context across paper sections.
- **Evaluation Suite:** System performance measured via Precision@K and Recall metrics.

## 🛠️ Installation & Setup

1. **Clone the repo:**

   ```bash
   git clone https://github.com/gitabdelhub/RAGinstein-Hybrid-Search-Engine.git
   ```

2. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

3. **Set up Environment Variables:**

   Copy `.env.example` to `.env` and add your `GOOGLE_API_KEY`.

   ```bash
   cp .env.example .env
   ```

## 📖 Usage

Run the main pipeline to query your documents:

```bash
python src/rag_pipeline.py --query "What are the latest findings in neural dynamics?"
```

---

Project inspired by the Boot.dev Search & RAG course by Isaac Flath.
