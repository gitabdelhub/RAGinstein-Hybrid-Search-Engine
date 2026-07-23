import argparse
import sys
sys.path.insert(0, ".")

from lib.hybrid_search import hybrid_search, rag_answer, ingest_file, ingest_folder


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Hybrid search + RAG over scientific papers"
    )
    subparsers = parser.add_subparsers(dest="command")

    # search
    p = subparsers.add_parser("search", help="Hybrid BM25 + semantic search")
    p.add_argument("query")
    p.add_argument("--limit", type=int, default=5)

    # rag
    p = subparsers.add_parser("rag", help="Ask a question — get a cited answer")
    p.add_argument("query")
    p.add_argument("--limit", type=int, default=5)

    # ingest
    p = subparsers.add_parser("ingest", help="Add a PDF or TXT file to the knowledge base")
    p.add_argument("path", help="Path to the PDF or TXT file")

    # ingest-folder
    p = subparsers.add_parser("ingest-folder", help="Index all PDFs/TXTs from the documents/ folder")
    p.add_argument("--folder", default=None, help="Custom folder path (default: documents/)")

    args = parser.parse_args()

    if args.command == "search":
        results, error = hybrid_search(args.query, args.limit)
        if error:
            print(f"Error: {error}")
        else:
            for r in results:
                authors = ", ".join(r["authors"][:2]) if r["authors"] else "Unknown"
                print(f"[{r['score']:.4f}] {r['title']} ({authors}, {r.get('year', '')})")

    elif args.command == "rag":
        print("Searching and generating answer...\n")
        answer, docs = rag_answer(args.query, args.limit)
        print(f"Answer:\n{answer}\n")
        if docs:
            print("References:")
            for i, d in enumerate(docs, start=1):
                authors = ", ".join(d["authors"][:2]) if d["authors"] else "Unknown"
                print(f"  [{i}] {d['title']} — {authors} ({d.get('year', '')})")

    elif args.command == "ingest":
        print(f"Ingesting: {args.path}")
        ok, msg = ingest_file(args.path)
        print(msg)

    elif args.command == "ingest-folder":
        n, errors = ingest_folder(args.folder)
        print(f"Ingested {n} document(s).")
        for e in errors:
            print(f"  Warning: {e}")

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
