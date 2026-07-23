import os
from dotenv import load_dotenv

from lib.keyword_search import InvertedIndex, tokenize_text, bm25_score, _paper_to_text
from lib.semantic_search import SemanticSearch
from lib.search_utils import load_papers, save_user_papers, UPLOADS_PATH, CACHE_PATH

load_dotenv()


def rrf(ranked_lists: list[list], k: int = 60) -> list[tuple]:
    scores: dict = {}
    for ranked in ranked_lists:
        for rank, doc_id in enumerate(ranked):
            scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (k + rank + 1)
    return sorted(scores.items(), key=lambda x: x[1], reverse=True)


def hybrid_search(query: str, n_results: int = 5) -> tuple[list[dict], str | None]:
    idx = InvertedIndex()
    try:
        idx.load()
    except FileNotFoundError:
        return [], "Keyword index not found. Please build the index first."

    sem = SemanticSearch()
    try:
        sem.load()
    except FileNotFoundError:
        return [], "Semantic index not found. Please build the index first."

    query_tokens = tokenize_text(query)
    if not query_tokens:
        return [], "Query is empty after tokenization."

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
                bm25_score(tf, idx.doc_lengths.get(doc_id, 1), idx.avgdl, df, N)

    kw_ranked  = [d for d, _ in sorted(keyword_scores.items(), key=lambda x: x[1], reverse=True)]
    sem_results = sem.search(query, n_results * 3)
    sem_ranked  = [r["id"] for r in sem_results]

    combined = rrf([kw_ranked, sem_ranked])

    results = []
    for doc_id, score in combined[:n_results]:
        paper = idx.docmap.get(doc_id)
        if paper is None:
            continue
        results.append({
            "id":       doc_id,
            "title":    paper.get("title", ""),
            "authors":  paper.get("authors", []),
            "year":     paper.get("year", ""),
            "source":   paper.get("source", ""),
            "abstract": paper.get("abstract", ""),
            "score":    round(score, 4),
        })

    return results, None


def rag_answer(query: str, n_results: int = 5) -> tuple[str, list[dict]]:
    results, error = hybrid_search(query, n_results)
    if error:
        return f"Search error: {error}", []
    if not results:
        return "No relevant documents found in the knowledge base.", []

    api_key = os.getenv("GROQ_API_KEY")
    if not api_key or api_key == "test_key_for_ci_only":
        context_parts = []
        for i, r in enumerate(results, start=1):
            authors = ", ".join(r["authors"][:3]) if r["authors"] else "Unknown"
            if len(r["authors"]) > 3:
                authors += " et al."
            year    = r.get("year", "")
            snippet = r["abstract"][:200]
            context_parts.append(
                f"[{i}] {r['title']} ({authors}, {year})"
            )
        context = "\n".join(context_parts)
        
        mock_answer = f"Based on the retrieved documents: {context}. Note: This is a mock response for testing without a real API key."
        return mock_answer, results

    context_parts = []
    for i, r in enumerate(results, start=1):
        authors = ", ".join(r["authors"][:3]) if r["authors"] else "Unknown"
        if len(r["authors"]) > 3:
            authors += " et al."
        year    = r.get("year", "")
        snippet = r["abstract"][:400]
        context_parts.append(
            f"[{i}] {r['title']} ({authors}, {year})\n{snippet}"
        )
    context = "\n\n".join(context_parts)

    prompt = f"""You are a scientific assistant specialized in distributed systems research.
Answer the user's question using ONLY the provided references below.

IMPORTANT: Detect the language of the question and respond in that SAME language.
If the question is in French, answer in French. If in English, answer in English. Etc.

Rules:
- Cite sources inline using their number, e.g. [1], [2].
- Do not invent facts not present in the references.
- Be precise and structured. Aim for 4 to 8 sentences.
- If the references do not contain enough information, clearly state it in the same language.

References:
{context}

Question: {query}

Answer (in the same language as the question, with inline citations):"""

    try:
        from openai import OpenAI
        client = OpenAI(
            api_key  = api_key,
            base_url = "https://api.groq.com/openai/v1",
        )
        response = client.chat.completions.create(
            model    = "llama-3.3-70b-versatile",
            messages = [{"role": "user", "content": prompt}],
        )
        answer = response.choices[0].message.content
    except Exception as e:
        return f"LLM call failed: {e}", results

    return answer, results


def ingest_file(file_path: str) -> tuple[bool, str]:
    from lib.pdf_parser import parse_file
    from lib.keyword_search import build_command as build_kw
    from lib.semantic_search import SemanticSearch

    try:
        paper = parse_file(file_path)
    except Exception as e:
        return False, f"Parsing failed: {e}"

    try:
        save_user_papers([paper])
    except Exception as e:
        return False, f"Could not save paper: {e}"

    try:
        build_kw()
        sem = SemanticSearch()
        sem.load_model()
        sem.build()
    except Exception as e:
        return False, f"Index rebuild failed: {e}"

    return True, f"'{paper['title']}' ingested and indexes updated."


def ingest_folder(folder_path: str | None = None) -> tuple[int, list[str]]:
    from pathlib import Path
    folder = Path(folder_path) if folder_path else UPLOADS_PATH
    folder.mkdir(parents=True, exist_ok=True)

    supported = {".pdf", ".txt", ".md"}
    files     = [f for f in folder.iterdir() if f.suffix.lower() in supported]

    if not files:
        return 0, ["No supported files found in the folder."]

    errors   = []
    ingested = 0
    papers   = []

    from lib.pdf_parser import parse_file
    for f in files:
        try:
            papers.append(parse_file(f))
            ingested += 1
        except Exception as e:
            errors.append(f"{f.name}: {e}")

    if papers:
        save_user_papers(papers)
        from lib.keyword_search import build_command as build_kw
        build_kw()
        sem = SemanticSearch()
        sem.load_model()
        sem.build()

    return ingested, errors
