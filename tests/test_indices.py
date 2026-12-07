import tempfile
import unittest
from pathlib import Path

from index import Index
from inverted_index import InvertedIndex


class IndexTests(unittest.TestCase):
    def setUp(self):
        self.documents = [
            {"file_name": "alpha.txt", "content": "retrieval retrieval engine"},
            {"file_name": "beta.txt", "content": "retrieval engine query"},
        ]

    def test_simple_index_requires_every_query_term(self):
        index = Index(self.documents)

        self.assertEqual(
            index.search("the retrieval engine"), ["alpha.txt", "beta.txt"]
        )
        self.assertEqual(index.search("retrieval missing"), [])
        self.assertEqual(index.search("the and"), [])

    def test_inverted_index_ranks_by_term_frequency(self):
        index = InvertedIndex(self.documents)

        self.assertEqual(index.search("retrieval"), ["alpha.txt", "beta.txt"])

    def test_both_index_formats_round_trip(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            simple_path = Path(temporary_directory) / "nested" / "index.json"
            inverted_path = Path(temporary_directory) / "nested" / "inverted.json"
            Index(self.documents).create(simple_path)
            InvertedIndex(self.documents).create(inverted_path)

            simple_index = Index()
            simple_index.load(simple_path)
            inverted_index = InvertedIndex()
            inverted_index.load(inverted_path)

            self.assertEqual(
                simple_index.search("retrieval engine"), ["alpha.txt", "beta.txt"]
            )
            self.assertEqual(
                inverted_index.search("retrieval"), ["alpha.txt", "beta.txt"]
            )


if __name__ == "__main__":
    unittest.main()
