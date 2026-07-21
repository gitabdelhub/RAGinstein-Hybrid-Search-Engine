import argparse
import sys
sys.path.insert(0, ".")

from lib.keyword_search import search_command, build_command, TFIDFSearch


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Keyword search over scientific papers (BM25 or TF-IDF)"
    )
    subparsers = parser.add_subparsers(dest="command")

    # build
    subparsers.add_parser("build", help="Build the keyword index from the paper corpus")

    # bm25
    p = subparsers.add_parser("bm25", help="Search using BM25")
    p.add_argument("query")
    p.add_argument("--limit", type=int, default=5)

    # tfidf
    p = subparsers.add_parser("tfidf", help="Search using TF-IDF")
    p.add_argument("query")
    p.add_argument("--limit", type=int, default=5)

    args = parser.parse_args()

    if args.command == "build":
        build_command()

    elif args.command == "bm25":
        results = search_command(args.query, args.limit)
        _print_results(results)

    elif args.command == "tfidf":
        tfidf = TFIDFSearch()
        try:
            tfidf.load()
        except FileNotFoundError as e:
            print(f"Error: {e}")
            return
        results = tfidf.search(args.query, args.limit)
        _print_results(results)

    else:
        parser.print_help()


def _print_results(results: list) -> None:
    if not results:
        print("No results found.")
        return
    for r in results:
        authors = ", ".join(r["authors"][:2]) if r["authors"] else "Unknown"
        print(f"[{r['score']:.4f}] {r['title']} ({authors}, {r.get('year', '')})")


if __name__ == "__main__":
    main()
