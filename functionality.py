import os
import re
import string
from multiprocessing import Pool
from pathlib import Path

import docx
import pdfplumber
from stopwordsiso import stopwords

from config import DEFAULT_LANGUAGE, MAX_WORKERS


SUPPORTED_EXTENSIONS = {".txt", ".pdf", ".docx"}


def stopper(words, language=DEFAULT_LANGUAGE):
    """Remove language-specific stopwords from text."""
    selected_stopwords = set(stopwords(language))
    return " ".join(
        word for word in words.lower().split() if word not in selected_stopwords
    )


def remove_punctuation(text):
    """Remove ASCII punctuation from text."""
    return text.translate(str.maketrans("", "", string.punctuation))


def stem(word):
    """Apply a lightweight stemmer for the project's English-language examples."""
    suffixes = {
        "sses": "ss",
        "ies": "i",
        "ss": "ss",
        "s": "",
        "eed": "ee",
        "ed": "",
        "ing": "",
        "edly": "",
        "ingly": "",
    }

    for suffix, replacement in suffixes.items():
        if word.endswith(suffix):
            word = re.sub(f"{suffix}$", replacement, word)
            break

    common_endings = [
        "ational",
        "tional",
        "enci",
        "anci",
        "izer",
        "bli",
        "alli",
        "entli",
        "eli",
        "ousli",
        "ization",
        "ation",
        "ator",
        "alism",
        "iveness",
        "fulness",
        "ousness",
        "aliti",
        "iviti",
        "biliti",
        "logi",
    ]
    for ending in common_endings:
        if word.endswith(ending):
            word = word[:-len(ending)] + "e"
            break

    if len(word) > 1 and word[-1] == "y" and word[-2] not in "aeiou":
        word = word[:-1] + "i"

    return word


def normalize_text(text, language=DEFAULT_LANGUAGE):
    """Normalize text consistently for both document indexing and queries."""
    cleaned_text = stopper(remove_punctuation(text), language)
    return " ".join(stem(word) for word in cleaned_text.split())


def process_file(file_path, language=DEFAULT_LANGUAGE):
    """Read and normalize a supported text, PDF, or DOCX document."""
    file_path = Path(file_path)
    file_ext = file_path.suffix.lower()

    if file_ext == ".txt":
        with file_path.open("r", encoding="utf-8") as source:
            content = source.read()
    elif file_ext == ".pdf":
        with pdfplumber.open(str(file_path)) as pdf:
            content = " ".join(page.extract_text() or "" for page in pdf.pages)
    elif file_ext == ".docx":
        document = docx.Document(str(file_path))
        content = " ".join(paragraph.text for paragraph in document.paragraphs)
    else:
        raise ValueError(f"Unsupported document format: {file_path.suffix}")

    return {
        "file_name": file_path.name,
        "content": normalize_text(content, language),
    }


def extract(location, language=DEFAULT_LANGUAGE):
    """Extract supported files from a directory and assign stable document IDs."""
    location = Path(location)
    if not location.exists():
        raise FileNotFoundError(f"Documents directory does not exist: {location}")
    if not location.is_dir():
        raise NotADirectoryError(f"Documents path is not a directory: {location}")

    file_paths = sorted(
        (
            file_path
            for file_path in location.iterdir()
            if file_path.is_file() and file_path.suffix.lower() in SUPPORTED_EXTENSIONS
        ),
        key=lambda file_path: file_path.name.casefold(),
    )
    if not file_paths:
        return []

    worker_count = min(os.cpu_count() or 1, MAX_WORKERS, len(file_paths))
    with Pool(worker_count) as pool:
        data = pool.starmap(
            process_file, ((file_path, language) for file_path in file_paths)
        )

    for document_id, file_data in enumerate(data):
        file_data["id"] = document_id

    return data
