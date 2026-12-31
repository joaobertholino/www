"""Shared filesystem paths used by the site tools."""

from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
CONTENT_DIR = ROOT / "content"
PAGES_DIR = CONTENT_DIR / "pages"
DATA_DIR = CONTENT_DIR / "data"

ARXIV_LINKS_PATH = DATA_DIR / "archive-links.txt"
ARXIV_CACHE_PATH = DATA_DIR / "arxiv-cache.json"
MANUSCRIPT_INDEX_PATH = DATA_DIR / "manuscripts-index.json"
PREPRINTS_INDEX_PATH = DATA_DIR / "preprints-index.json"

GALLERY_DIR = ROOT / "gallery"
MANUSCRIPT_SOURCE_DIR = ROOT / "manuscripts" / "source"
MANUSCRIPT_PREVIEW_DIR = ROOT / "manuscripts" / "previews"
PREPRINTS_DIR = ROOT / "preprints"
