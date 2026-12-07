"""Default project paths and indexing settings."""

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DOCUMENTS_DIR = BASE_DIR / "documents"
INDICES_DIR = BASE_DIR / "indices"
INDEX_FILE = INDICES_DIR / "index.json"
INVERTED_INDEX_FILE = INDICES_DIR / "inverted_index.json"
DEFAULT_LANGUAGE = "en"
MAX_WORKERS = 4
