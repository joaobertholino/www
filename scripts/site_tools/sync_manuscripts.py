#!/usr/bin/env python3
"""Create browser-friendly PDF previews from local manuscript files."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

from .paths import (
    MANUSCRIPT_INDEX_PATH as INDEX_PATH,
    MANUSCRIPT_PREVIEW_DIR as PREVIEW_DIR,
    MANUSCRIPT_SOURCE_DIR as SOURCE_DIR,
    ROOT,
)


def manuscript_title(path: Path) -> str:
    return path.stem.replace("_", " ").replace("-", " ").strip()


def export_pdf(xournalpp: str, source: Path, preview: Path) -> None:
    if preview.exists() and preview.stat().st_mtime_ns >= source.stat().st_mtime_ns:
        return

    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    temporary = PREVIEW_DIR / f".{source.name}.tmp.pdf"
    try:
        result = subprocess.run(
            [xournalpp, f"--create-pdf={temporary}", str(source)],
            capture_output=True,
            text=True,
            timeout=180,
            check=False,
        )
    except subprocess.TimeoutExpired as error:
        raise RuntimeError(f"PDF export timed out for {source.name}") from error

    if result.returncode != 0 or not temporary.exists():
        detail = (result.stderr or result.stdout).strip()
        temporary.unlink(missing_ok=True)
        message = f"Could not export {source.name} to PDF"
        if detail:
            message += f": {detail}"
        raise RuntimeError(message)
    temporary.replace(preview)


def copy_pdf(source: Path, preview: Path) -> None:
    if preview.exists() and preview.stat().st_mtime_ns >= source.stat().st_mtime_ns:
        return

    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    temporary = PREVIEW_DIR / f".{source.name}.tmp"
    shutil.copy2(source, temporary)
    temporary.replace(preview)


def sync_manuscripts() -> int:
    SOURCE_DIR.mkdir(parents=True, exist_ok=True)
    sources = sorted(
        (
            path
            for path in SOURCE_DIR.iterdir()
            if path.is_file() and path.suffix.casefold() in {".pdf", ".xopp"}
        ),
        key=lambda path: path.name.casefold(),
    )
    xopp_sources = [path for path in sources if path.suffix.casefold() == ".xopp"]
    needs_xournalpp = any(
        not (PREVIEW_DIR / f"{source.name}.pdf").exists()
        or (PREVIEW_DIR / f"{source.name}.pdf").stat().st_mtime_ns < source.stat().st_mtime_ns
        for source in xopp_sources
    )
    xournalpp = shutil.which("xournalpp") if needs_xournalpp else None
    if needs_xournalpp and xournalpp is None:
        raise RuntimeError("Xournal++ is required to export manuscript previews (xournalpp not found on PATH)")

    records = []
    for source in sources:
        if source.suffix.casefold() == ".pdf":
            preview = PREVIEW_DIR / source.name
            copy_pdf(source, preview)
        else:
            preview = PREVIEW_DIR / f"{source.name}.pdf"
            if xournalpp is not None:
                export_pdf(xournalpp, source, preview)
        records.append(
            {
                "title": manuscript_title(source),
                "preview": preview.relative_to(ROOT).as_posix(),
            }
        )

    INDEX_PATH.parent.mkdir(parents=True, exist_ok=True)
    serialized = json.dumps(records, ensure_ascii=False, indent=2) + "\n"
    temporary_index = INDEX_PATH.with_suffix(".json.tmp")
    temporary_index.write_text(serialized, encoding="utf-8")
    temporary_index.replace(INDEX_PATH)
    return len(records)


def main() -> int:
    try:
        count = sync_manuscripts()
    except (OSError, RuntimeError) as error:
        print(f"Manuscript preview update failed: {error}", file=sys.stderr)
        return 1
    print(f"Prepared {count} manuscript PDF preview(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
