"""
api.py — RAGinstein FastAPI Backend
Production-ready: verifies & rebuilds indexes on startup, caches all resources globally.
"""

import sys
import re
import os
import logging
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "cli"))

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from contextlib import asynccontextmanager
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger("raginstein")

# ── Lazy imports (avoids circular import at module level) ──────────────────────
from lib.search_utils import load_papers, save_user_papers, UPLOADS_PATH, CACHE_PATH
from lib.keyword_search import InvertedIndex, build_command as build_kw_index
from lib.semantic_search import SemanticSearch

# ── Global singletons – loaded ONCE at startup ─────────────────────────────────
_bm25_index: InvertedIndex | None = None
_semantic:   SemanticSearch | None = None

MIN_EXPECTED_DOCS = 10  # if index has fewer docs than this, consider it corrupt


def _ensure_bm25_index() -> InvertedIndex:
    global _bm25_index
    if _bm25_index is not None and len(_bm25_index.docmap) >= MIN_EXPECTED_DOCS:
        return _bm25_index

    index_path = CACHE_PATH / "index.pkl"
    papers = load_papers()
    n_papers = len(papers)
    log.info(f"Corpus has {n_papers} papers.")

    # Load existing index and check it's complete
    if index_path.exists():
        tmp = InvertedIndex()
        tmp.load()
        if len(tmp.docmap) >= n_papers * 0.9:   # allow 10% tolerance
            log.info(f"BM25 index OK: {len(tmp.docmap)} docs, {len(tmp.index)} terms.")
            _bm25_index = tmp
            return _bm25_index
        else:
            log.warning(f"BM25 index incomplete ({len(tmp.docmap)}/{n_papers} docs) — rebuilding.")

    # Rebuild
    log.info("Building BM25/TF-IDF index from scratch…")
    build_kw_index()
    idx = InvertedIndex()
    idx.load()
    log.info(f"BM25 index built: {len(idx.docmap)} docs, {len(idx.index)} terms.")
    _bm25_index = idx
    return _bm25_index


def _ensure_semantic() -> SemanticSearch:
    global _semantic
    if _semantic is not None:
        return _semantic

    sem = SemanticSearch()
    try:
        sem.load()
        # Quick sanity-check: try a dummy search
        sem.search("test", 1)
        log.info("Semantic index loaded OK.")
    except Exception as e:
        log.warning(f"Semantic index unavailable ({e}) — building…")
        sem.load_model()
        sem.build()
        log.info("Semantic index built.")
    _semantic = sem
    return _semantic


# ── Startup / shutdown ─────────────────────────────────────────────────────────

app = FastAPI(title="RAGinstein API", version="0.4.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Internal search helpers ────────────────────────────────────────────────────

def _rrf(ranked_lists: list[list], k: int = 60) -> list[tuple]:
    scores: dict = {}
    for ranked in ranked_lists:
        for rank, doc_id in enumerate(ranked):
            scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (k + rank + 1)
    return sorted(scores.items(), key=lambda x: x[1], reverse=True)


def _do_hybrid_search(query: str, n_results: int = 5) -> tuple[list[dict], str | None]:
    from lib.keyword_search import tokenize_text, bm25_score, _paper_to_text

    idx = _ensure_bm25_index()
    sem = _ensure_semantic()

    # Always run semantic search — it's language-agnostic and handles French queries well
    sem_results = sem.search(query, n_results * 3)
    sem_ranked  = [r["id"] for r in sem_results]

    query_tokens = tokenize_text(query)
    kw_ranked: list = []

    if query_tokens:
        N = len(idx.docmap)
        keyword_scores: dict[str, float] = {}

        for token in query_tokens:
            if token not in idx.index:
                continue
            df = len(idx.index[token])
            for doc_id in idx.index[token]:
                paper  = idx.docmap[doc_id]
                tokens = tokenize_text(_paper_to_text(paper))
                tf     = sum(1 for t in tokens if t == token)
                keyword_scores[doc_id] = keyword_scores.get(doc_id, 0.0) + \
                    bm25_score(tf, idx.doc_lengths.get(doc_id, 1),
                               idx.avgdl, df, N)

        kw_ranked = [d for d, _ in sorted(keyword_scores.items(), key=lambda x: x[1], reverse=True)]

    # RRF fusion — if BM25 found nothing, result = pure semantic
    combined = _rrf([kw_ranked, sem_ranked]) if kw_ranked else [(doc_id, 1.0) for doc_id in sem_ranked[:n_results]]

    if not combined:
        log.warning("No results from hybrid or semantic — index may be empty.")
        return [], "Aucun résultat trouvé."

    results = []
    for doc_id, score in combined[:n_results]:
        paper = idx.docmap.get(doc_id)
        if paper is None:
            # Might be from semantic only — look up by id in sem_results
            paper = next((r for r in sem_results if r.get("id") == doc_id), None)
        if paper is None:
            continue
        results.append(_format_paper(paper, score, doc_id))

    return results, None


def _format_paper(paper: dict, score: float = 1.0, doc_id: str | None = None) -> dict:
    source = paper.get("source", "")
    arxiv_url = _get_arxiv_url(source)
    return {
        "id":      doc_id or str(paper.get("id", "")),
        "title":   paper.get("title", "Untitled"),
        "authors": paper.get("authors", []),
        "year":    paper.get("year", ""),
        "content": paper.get("abstract", paper.get("chunk", "")),
        "url":     arxiv_url,
        "score":   round(float(score), 4),
    }


def _get_arxiv_url(source_str: str) -> str | None:
    if not source_str:
        return None
    m = re.search(r"arXiv:?([0-9]+\.[0-9]+)", source_str, re.IGNORECASE)
    if m:
        return f"https://arxiv.org/abs/{m.group(1)}"
    if "arxiv.org" in source_str.lower():
        return source_str
    return None


def _call_llm(prompt: str) -> str:
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key or api_key == "test_key_for_ci_only":
        raise ValueError(
            "GROQ_API_KEY is not set. Add a valid key to .env to enable AI answers."
        )
    from openai import OpenAI
    client = OpenAI(api_key=api_key, base_url="https://api.groq.com/openai/v1")
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
        max_tokens=800,
        stop=["\n\nQuestion:", "La réponse est", "La question est"],
    )
    return response.choices[0].message.content.strip()


# ── Request models ─────────────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    query: str

class SearchRequest(BaseModel):
    query: str
    method: str = "hybrid"
    limit: int = 5


# ── API Endpoints ──────────────────────────────────────────────────────────────

@app.get("/api/stats")
def get_stats():
    try:
        papers = load_papers()
        count = len(papers)
    except Exception:
        count = 0
    return {"total_papers": count}


@app.post("/api/chat")
def chat_endpoint(req: ChatRequest):
    query = req.query.strip()
    if not query:
        raise HTTPException(status_code=400, detail="Query cannot be empty.")

    results, error = _do_hybrid_search(query, n_results=5)
    if error or not results:
        return {
            "answer": "Aucun article pertinent trouvé dans la banque de données pour cette question.",
            "docs": []
        }

    # Build context
    context_parts = []
    for i, r in enumerate(results, 1):
        authors_list = r.get("authors") or []
        authors = ", ".join(authors_list[:3])
        if len(authors_list) > 3:
            authors += " et al."
        snippet = (r.get("content") or "")[:600]
        context_parts.append(f"[{i}] Title: {r['title']}\nAuthors: {authors} ({r.get('year','')})\nContent: {snippet}")
    context = "\n\n---\n\n".join(context_parts)

    prompt = f"""You are RAGinstein, a scientific assistant for distributed systems research.

USER QUESTION: {query}

INSTRUCTIONS:
1. Answer ONLY based on the references provided below.
2. Detect the language of the USER QUESTION and respond in that EXACT same language.
3. Cite sources inline: [1], [2], etc.
4. Write a concise, structured answer of 3-6 sentences.
5. Do NOT repeat yourself. Write your answer ONCE, then stop.
6. If the references don't cover the topic, say so briefly in the same language.

REFERENCES:
{context}

ANSWER (in the same language as the user question, concise, no repetition):"""

    try:
        answer = _call_llm(prompt)
    except ValueError as e:
        log.warning(f"LLM not configured: {e}")
        return {
            "answer": (
                "La génération de réponse IA est désactivée : aucune clé "
                "`GROQ_API_KEY` valide n'est configurée. Ajoutez-la dans `.env` "
                "pour activer les réponses rédigées. Voici les articles les plus "
                "pertinents trouvés pour votre question :"
            ),
            "docs": results
        }
    except Exception as e:
        log.error(f"LLM error: {e}")
        return {
            "answer": (
                "La réponse IA n'a pas pu être générée (clé API invalide ou "
                "service indisponible). Voici les articles les plus pertinents "
                "trouvés pour votre question :"
            ),
            "docs": results
        }

    return {"answer": answer, "docs": results}


@app.post("/api/search")
def search_endpoint(req: SearchRequest):
    query = req.query.strip()
    if not query:
        return {"results": []}

    method = req.method.lower()

    try:
        if method == "bm25":
            from lib.keyword_search import _run_bm25
            idx = _ensure_bm25_index()
            raw = _run_bm25(idx, query, req.limit)
            results = [_format_paper(r, r.get("score", 1.0), r.get("id")) for r in raw]

        elif method == "tfidf":
            from lib.keyword_search import tokenize_text, tfidf_score, _paper_to_text
            from collections import defaultdict
            idx = _ensure_bm25_index()
            query_tokens = tokenize_text(query)
            N = len(idx.docmap)
            scores: dict = defaultdict(float)
            for token in query_tokens:
                if token not in idx.index:
                    continue
                df = len(idx.index[token])
                for doc_id in idx.index[token]:
                    paper  = idx.docmap[doc_id]
                    tokens = tokenize_text(_paper_to_text(paper))
                    tf     = sum(1 for t in tokens if t == token)
                    scores[doc_id] += tfidf_score(tf, df, N)
            top = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:req.limit]
            results = [_format_paper(idx.docmap[d], s, d) for d, s in top]

        elif method == "semantic":
            sem = _ensure_semantic()
            raw = sem.search(query, req.limit)
            results = [_format_paper(r, r.get("score", 1.0), r.get("id")) for r in raw]

        else:  # hybrid (default)
            results, _ = _do_hybrid_search(query, req.limit)

    except Exception as e:
        log.error(f"Search error: {e}")
        return {"results": [], "error": str(e)}

    return {"results": results}


@app.post("/api/upload")
async def upload_endpoint(file: UploadFile = File(...)):
    from lib.pdf_parser import parse_file

    UPLOADS_PATH.mkdir(parents=True, exist_ok=True)
    dest = UPLOADS_PATH / file.filename
    dest.write_bytes(await file.read())

    try:
        paper = parse_file(str(dest))
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"Could not parse file: {e}")

    save_user_papers([paper])

    # Rebuild indexes and reset singletons
    global _bm25_index, _semantic
    _bm25_index = None
    _semantic   = None
    _ensure_bm25_index()
    _ensure_semantic()

    return {"success": True, "message": f"'{paper['title']}' indexé avec succès."}


# ── Serve React build ──────────────────────────────────────────────────────────

FRONTEND_DIST = Path(__file__).resolve().parent / "raginstein_frontend" / "dist"

if FRONTEND_DIST.exists():
    app.mount("/assets", StaticFiles(directory=FRONTEND_DIST / "assets"), name="assets")

    @app.get("/{full_path:path}")
    def serve_frontend(full_path: str):
        fp = FRONTEND_DIST / full_path
        if fp.exists() and fp.is_file():
            return FileResponse(fp)
        return FileResponse(FRONTEND_DIST / "index.html")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=3000)
