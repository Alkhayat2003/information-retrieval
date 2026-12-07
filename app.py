import argparse
from pathlib import Path
import sys

from config import (
    DEFAULT_LANGUAGE,
    DOCUMENTS_DIR,
    INDICES_DIR,
    INDEX_FILE,
    INVERTED_INDEX_FILE,
)
from functionality import extract
from index import Index
from inverted_index import InvertedIndex


def build_indices(documents_dir, indices_dir, language, index_type):
    documents = extract(documents_dir, language)
    if not documents:
        raise ValueError(f"No supported documents found in {documents_dir}")

    if index_type in ("simple", "both"):
        index_path = indices_dir / INDEX_FILE.name
        Index(documents).create(index_path)
        print(f"Created simple index: {index_path}")

    if index_type in ("inverted", "both"):
        inverted_index_path = indices_dir / INVERTED_INDEX_FILE.name
        InvertedIndex(documents).create(inverted_index_path)
        print(f"Created inverted index: {inverted_index_path}")

    print(f"Indexed {len(documents)} document(s).")


def search_indices(indices_dir, language, index_type, query):
    if index_type in ("simple", "both"):
        index = Index()
        index.load(indices_dir / INDEX_FILE.name)
        results = index.search(query, language=language)
        print("Simple index:")
        print_results(results)

    if index_type in ("inverted", "both"):
        inverted_index = InvertedIndex()
        inverted_index.load(indices_dir / INVERTED_INDEX_FILE.name)
        results = inverted_index.search(query, language=language)
        print("Inverted index (ranked):")
        print_results(results)


def print_results(results):
    if results:
        for result in results:
            print(f"- {result}")
    else:
        print("No matching documents.")


def create_parser():
    parser = argparse.ArgumentParser(
        description="Build and search document and inverted indexes."
    )
    commands = parser.add_subparsers(dest="command")

    build_parser = commands.add_parser("build", help="Build one or both indexes.")
    build_parser.add_argument(
        "--documents",
        type=Path,
        default=DOCUMENTS_DIR,
        help="Directory containing .txt, .pdf, or .docx files.",
    )
    build_parser.add_argument(
        "--indices-dir",
        type=Path,
        default=INDICES_DIR,
        help="Directory where index JSON files are written.",
    )
    build_parser.add_argument(
        "--language",
        default=DEFAULT_LANGUAGE,
        help="Stopword language code (default: en).",
    )
    build_parser.add_argument(
        "--index-type",
        choices=("simple", "inverted", "both"),
        default="both",
        help="Which index format to build (default: both).",
    )

    search_parser = commands.add_parser("search", help="Search a saved index.")
    search_parser.add_argument("query", help="Words to search for.")
    search_parser.add_argument(
        "--indices-dir",
        type=Path,
        default=INDICES_DIR,
        help="Directory containing index JSON files.",
    )
    search_parser.add_argument(
        "--language",
        default=DEFAULT_LANGUAGE,
        help="Stopword language code (default: en).",
    )
    search_parser.add_argument(
        "--index-type",
        choices=("simple", "inverted", "both"),
        default="both",
        help="Which index format to search (default: both).",
    )
    return parser


def main(argv=None):
    arguments = list(sys.argv[1:] if argv is None else argv)
    if not arguments:
        arguments = ["build"]
    parser = create_parser()
    parsed = parser.parse_args(arguments)

    try:
        if parsed.command == "build":
            build_indices(
                parsed.documents,
                parsed.indices_dir,
                parsed.language,
                parsed.index_type,
            )
        elif parsed.command == "search":
            search_indices(
                parsed.indices_dir,
                parsed.language,
                parsed.index_type,
                parsed.query,
            )
        else:
            parser.print_help()
    except (OSError, ValueError) as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
