import json
from pathlib import Path

from config import DEFAULT_LANGUAGE, INVERTED_INDEX_FILE
from functionality import normalize_text

class InvertedIndex:
    def __init__(self, docs=None):
        """
        Initialize the InvertedIndex with the given documents.

        :param docs: Documents containing 'file_name' and normalized 'content'.
        """
        self.inverted_index = {}
        if docs:
            for doc in docs:
                file_id = doc["file_name"]
                for word in doc['content'].split():
                    if word not in self.inverted_index:
                        self.inverted_index[word] = {}
                    if file_id not in self.inverted_index[word]:
                        self.inverted_index[word][file_id] = 0
                    self.inverted_index[word][file_id] += 1

    def create(self, file_path=INVERTED_INDEX_FILE):
        """
        Create a JSON file with the inverted index.

        :raises IOError: If there is an error writing the file.
        """
        file_path = Path(file_path)
        file_path.parent.mkdir(parents=True, exist_ok=True)
        sorted_inverted_index = {
            key: dict(sorted(postings.items()))
            for key, postings in sorted(self.inverted_index.items())
        }
        with file_path.open("w", encoding="utf-8") as json_file:
            json.dump(sorted_inverted_index, json_file, indent=4, ensure_ascii=False)

    def load(self, file_path=INVERTED_INDEX_FILE):
        """
        Load the inverted index from a JSON file.

        :param file_path: Path to the JSON file to load.
        :raises IOError: If there is an error reading the file.
        """
        with Path(file_path).open("r", encoding="utf-8") as json_file:
            self.inverted_index = json.load(json_file)

    def search(self, query, language=DEFAULT_LANGUAGE):
        """
        Search for the given query in the inverted index and return the list of document IDs.

        :param query: Query string containing the words to search for.
        :return: File names ranked by the frequency of the query words.
        """
        query_words = normalize_text(query, language).split()
        if not query_words:
            return []
        result_docs = {}

        for word in query_words:
            if word in self.inverted_index:
                for doc, freq in self.inverted_index[word].items():
                    result_docs[doc] = result_docs.get(doc, 0) + freq

        sorted_result_docs = sorted(
            result_docs.items(), key=lambda item: (-item[1], item[0])
        )
        return [doc for doc, _ in sorted_result_docs]
