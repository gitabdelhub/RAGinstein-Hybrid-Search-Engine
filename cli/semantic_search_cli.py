import argparse
import sys
sys.path.insert(0, ".")

from lib.semantic_search import SemanticSearch


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Semantic vector search over scientific papers (ChromaDB)"
    )
    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser("build", help="Build the semantic index (embeds all papers)")

    p = subparsers.add_parser("search", help="Search using dense embeddings")
    p.add_argument("query")
    p.add_argument("--limit", type=int, default=5)

    args = parser.parse_args()
    sem  = SemanticSearch()

    if args.command == "build":
        print("Building semantic index — this may take a moment...")
        sem.load_model()
        sem.build()
        print("Done.")

    elif args.command == "search":
        try:
            sem.load()
        except FileNotFoundError as e:
            print(f"Error: {e}")
            return
        results = sem.search(args.query, args.limit)
        for r in results:
            authors = r.get("authors", "")
            if isinstance(authors, list):
                authors = ", ".join(authors[:2])
            print(f"[{r['score']:.4f}] {r['title']} ({authors}, {r.get('year', '')})")
            print(f"   {r['chunk'][:120]}...")

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
