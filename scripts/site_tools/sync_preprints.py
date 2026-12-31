#!/usr/bin/env python3
"""Index local preprint PDFs and their optional sidecar metadata."""

from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from .paths import PREPRINTS_DIR, PREPRINTS_INDEX_PATH as INDEX_PATH, ROOT


def display_title(path: Path) -> str:
    return path.stem.replace("_", " ").replace("-", " ").strip()


def read_metadata(pdf: Path) -> dict[str, object]:
    metadata_path = pdf.with_suffix(".json")
    if not metadata_path.exists():
        return {}
    try:
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ValueError(f"Invalid metadata in {metadata_path.relative_to(ROOT)}") from error
    if not isinstance(metadata, dict):
        raise ValueError(f"Metadata in {metadata_path.relative_to(ROOT)} must be a JSON object")

    authors = metadata.get("authors", [])
    if isinstance(authors, str):
        authors = [authors]
    if not isinstance(authors, list):
        raise ValueError(f"The authors field in {metadata_path.relative_to(ROOT)} must be a list")
    return {
        "title": str(metadata.get("title", "")).strip(),
        "authors": [str(author).strip() for author in authors if str(author).strip()],
        "summary": str(metadata.get("abstract", "")).strip(),
        "date": str(metadata.get("date", "")).strip(),
    }


def sync_preprints() -> int:
    PREPRINTS_DIR.mkdir(parents=True, exist_ok=True)
    pdfs = [
        path
        for path in PREPRINTS_DIR.iterdir()
        if path.is_file() and path.suffix.casefold() == ".pdf"
    ]
    pdfs.sort(key=lambda path: (path.stat().st_mtime_ns, path.name.casefold()), reverse=True)

    revision_hash = hashlib.sha256()
    items = []
    for pdf in pdfs:
        stat = pdf.stat()
        metadata = read_metadata(pdf)
        updated = datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc).date().isoformat()
        item = {
            "title": str(metadata.get("title") or display_title(pdf)),
            "authors": metadata.get("authors", []),
            "summary": str(metadata.get("summary", "")),
            "date": str(metadata.get("date", "")),
            "preview": pdf.relative_to(ROOT).as_posix(),
            "updated": updated,
            "source_file": pdf.name,
            "source_sha256": hashlib.sha256(pdf.read_bytes()).hexdigest(),
        }
        metadata_path = pdf.with_suffix(".json")
        if metadata_path.exists():
            revision_hash.update(hashlib.sha256(metadata_path.read_bytes()).digest())
        revision_hash.update(json.dumps(item, ensure_ascii=False, sort_keys=True).encode("utf-8"))
        items.append(item)

    index = {"revision": revision_hash.hexdigest()[:20], "items": items}
    serialized = json.dumps(index, ensure_ascii=False, indent=2) + "\n"
    temporary_path = INDEX_PATH.with_suffix(".json.tmp")
    temporary_path.write_text(serialized, encoding="utf-8")
    temporary_path.replace(INDEX_PATH)
    return len(items)


def main() -> int:
    try:
        count = sync_preprints()
    except (OSError, ValueError, RuntimeError) as error:
        print(f"Pre-print index update failed: {error}", file=sys.stderr)
        return 1
    print(f"Indexed {count} pre-print PDF(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
