from __future__ import annotations
import os
from pathlib import Path
from dotenv import load_dotenv
from typing import Any, List
from langchain_community.document_loaders import TextLoader, PyPDFLoader

# Load environment variables
load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parent

DOCS_DIR = Path(os.getenv("DOCS_DIR", PROJECT_ROOT / "docs"))
CHROMA_DIR = Path(os.getenv("CHROMA_DIR", PROJECT_ROOT / "chroma_db"))
COLLECTION_NAME = os.getenv("COLLECTION_NAME", "my_collection")
MODEL_NAME = os.getenv("MODEL_NAME", "gemini-2.5-pro")
EMBED_MODEL = os.getenv("EMBED_MODEL", "text-embedding-004")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")


def get_env_variable(key: str, default: str | None = None) -> str:
    """Safely fetch environment variables with an optional default."""
    value = os.getenv(key, default)
    if value is None:
        raise EnvironmentError(f"Required environment variable '{key}' not set")
    return value


def ensure_dirs() -> None:
    """Ensure docs and chroma directories exist."""
    CHROMA_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_DIR.mkdir(parents=True, exist_ok=True)


def load_documents(docs_path: str | Path = DOCS_DIR):
    """
    Load documents from a directory. Supports .txt and .pdf for now.
    """
    docs_path = Path(docs_path)
    if not docs_path.exists():
        raise FileNotFoundError(f"Docs directory not found: {docs_path}")

    loaders = []
    for file in docs_path.glob("**/*"):
        if file.suffix.lower() == ".txt":
            loaders.append(TextLoader(str(file)))
        elif file.suffix.lower() == ".pdf":
            loaders.append(PyPDFLoader(str(file)))

    documents = []
    for loader in loaders:
        documents.extend(loader.load())

    return documents


def docs2str(docs: List[Any]) -> str:
    """Convert list of documents into a single string for context passing."""
    return "\n\n".join(getattr(doc, "page_content", str(doc)) for doc in docs)


def banner(text: str) -> None:
    """Pretty-print a banner message."""
    print("\n" + "=" * 80)
    print(text)
    print("=" * 80 + "\n")
