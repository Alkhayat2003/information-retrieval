import json
from pathlib import Path

from config import DEFAULT_LANGUAGE, INDEX_FILE
from functionality import normalize_text

class Index:
    def __init__(self, docs=None):
        """
        Initializes the index with the given documents.

        :param docs: List of documents with 'file_name' and 'content'.
        """
        self.index = {}
        if docs:
            for doc in docs:
                file_name = doc['file_name']
                clean_content = doc['content']
                # Directly split the cleaned content and store it in the index
                self.index[file_name] = clean_content.split()

    def create(self, file_path=INDEX_FILE):
        """
        Creates a JSON file representing the index.

        :raises IOError: If there is an error writing the file.
        """
        file_path = Path(file_path)
        file_path.parent.mkdir(parents=True, exist_ok=True)
        sorted_index = {key: sorted(words) for key, words in sorted(self.index.items())}
        with file_path.open("w", encoding="utf-8") as json_file:
            json.dump(sorted_index, json_file, indent=4, ensure_ascii=False)

    def load(self, file_path=INDEX_FILE):
        """
        Load the index from a JSON file.

        :param file_path: Path to the JSON file to load.
        :raises IOError: If there is an error reading the file.
        """
        with Path(file_path).open("r", encoding="utf-8") as json_file:
            self.index = json.load(json_file)

    def search(self, query, language=DEFAULT_LANGUAGE):
        """
        Search for the given query in the index and return the list of file names.

        :param query: Query string containing the words to search for.
        :return: List of file names containing the query words.
        """
        query_words = normalize_text(query, language).split()
        if not query_words:
            return []
        result_files = []

        for file_name, words in self.index.items():
            if all(word in words for word in query_words):
                result_files.append(file_name)

        return result_files
