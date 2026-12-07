# Information Retrieval Project

مشروع بسيط لاسترجاع المعلومات من مجموعة مستندات، وإنشاء فهرس مباشر وفهرس معكوس، ثم البحث فيهما.

An information retrieval project that indexes a collection of documents and searches them using a simple index or a ranked inverted index.

## Features

- Reads `.txt`, `.pdf`, and `.docx` files from the documents directory.
- Normalizes text by removing punctuation and stopwords, then applies a lightweight stemmer.
- Builds a simple per-document index and a term-to-document inverted index.
- Searches saved JSON indexes; inverted-index results are ranked by term frequency.
- Keeps paths and default settings in `config.py`.

## Requirements

- Python 3.9 or newer
- Dependencies listed in `requirements.txt`

## Setup

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
```

## Usage

Build both indexes from the sample documents:

```powershell
py app.py build
```

Running `py app.py` with no command also builds both indexes, preserving the original entry-point behavior.

Search both saved indexes:

```powershell
py app.py search "information retrieval"
```

Build only one index, or choose another input/output directory:

```powershell
py app.py build --index-type inverted
py app.py build --documents "P:\path\to\documents" --indices-dir "P:\path\to\indices"
```

Search a specific index:

```powershell
py app.py search "document frequency" --index-type inverted
```

Use `--language` with an ISO language code supported by `stopwordsiso` when indexing and searching. Use the same language for both operations.

Run the automated checks with:

```powershell
py -m unittest discover -s tests -v
```

## Project layout

```text
.
├── app.py
├── config.py
├── functionality.py
├── index.py
├── inverted_index.py
├── tests/                 # Unit tests
├── .github/workflows/     # GitHub Actions checks
├── documents/             # Sample and source documents
└── indices/               # Generated JSON index files
```

The generated files are `indices/index.json` and `indices/inverted_index.json`. Add source documents to `documents/`, then rebuild the indexes after changing the collection.

## License

This project is distributed under the [MIT License](./LICENSE).

The sample JSON indexes are included so the search command can be tried immediately. Run the build command to regenerate them from the sample documents.
