#!/usr/bin/env python3
"""Fetch arXiv metadata for links listed in content/data/archive-links.txt."""

from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from urllib.error import URLError
from urllib.parse import urlencode, unquote, urlparse
from urllib.request import Request, urlopen

from .paths import (
    ARXIV_CACHE_PATH as CACHE_PATH,
    ARXIV_LINKS_PATH as LINKS_PATH,
    ROOT,
)


API_URL = "https://export.arxiv.org/api/query"
ATOM_NS = {"atom": "http://www.w3.org/2005/Atom"}
ARXIV_ID_RE = re.compile(r"^(?:[a-z][a-z.-]*/\d{7}|\d{4}\.\d{4,5})(?:v\d+)?$", re.IGNORECASE)


def normalize_arxiv_id(value: str) -> str:
    candidate = value.strip()
    if "://" in candidate:
        parsed = urlparse(candidate)
        if parsed.hostname not in {"arxiv.org", "www.arxiv.org"}:
            raise ValueError("URL must use arxiv.org")
        path = unquote(parsed.path).strip("/")
        if path.startswith("abs/"):
            candidate = path[4:]
        elif path.startswith("pdf/"):
            candidate = path[4:]
            if candidate.endswith(".pdf"):
                candidate = candidate[:-4]
        else:
            raise ValueError("URL must point to an arXiv abstract or PDF")

    candidate = candidate.strip().strip("/")
    if not ARXIV_ID_RE.fullmatch(candidate):
        raise ValueError("could not read a valid arXiv identifier")
    return re.sub(r"v\d+$", "", candidate, flags=re.IGNORECASE)


def read_link_ids() -> list[str]:
    if not LINKS_PATH.exists():
        raise FileNotFoundError(f"Missing input file: {LINKS_PATH.relative_to(ROOT)}")

    identifiers: list[str] = []
    seen: set[str] = set()
    for line_number, line in enumerate(LINKS_PATH.read_text(encoding="utf-8").splitlines(), start=1):
        value = line.strip()
        if not value or value.startswith("#"):
            continue
        try:
            identifier = normalize_arxiv_id(value)
        except ValueError as error:
            raise ValueError(f"content/data/archive-links.txt:{line_number}: {error}: {value}") from error
        if identifier not in seen:
            identifiers.append(identifier)
            seen.add(identifier)
    return identifiers


def load_cache() -> dict[str, dict[str, object]]:
    if not CACHE_PATH.exists():
        return {}
    records = json.loads(CACHE_PATH.read_text(encoding="utf-8"))
    if not isinstance(records, list):
        raise ValueError("content/data/arxiv-cache.json must contain a JSON list")
    cached: dict[str, dict[str, object]] = {}
    for record in records:
        if isinstance(record, dict) and record.get("id"):
            cached[str(record["id"])] = record
    return cached


def fetch_metadata(identifiers: list[str]) -> dict[str, dict[str, object]]:
    fetched: dict[str, dict[str, object]] = {}
    for start in range(0, len(identifiers), 50):
        batch = identifiers[start : start + 50]
        query = urlencode({"id_list": ",".join(batch), "max_results": len(batch)})
        request = Request(
            f"{API_URL}?{query}",
            headers={"User-Agent": "MathPersonalSite/1.0 (arXiv metadata sync)"},
        )
        try:
            with urlopen(request, timeout=30) as response:
                feed = ET.fromstring(response.read())
        except (URLError, TimeoutError, ET.ParseError) as error:
            raise RuntimeError(f"Could not fetch arXiv metadata: {error}") from error

        for entry in feed.findall("atom:entry", ATOM_NS):
            id_element = entry.find("atom:id", ATOM_NS)
            if id_element is None or not id_element.text:
                continue
            try:
                identifier = normalize_arxiv_id(id_element.text)
            except ValueError:
                continue
            authors = [
                author.findtext("atom:name", default="", namespaces=ATOM_NS).strip()
                for author in entry.findall("atom:author", ATOM_NS)
            ]
            fetched[identifier] = {
                "id": identifier,
                "title": " ".join(entry.findtext("atom:title", default="", namespaces=ATOM_NS).split()),
                "authors": [author for author in authors if author],
                "summary": " ".join(entry.findtext("atom:summary", default="", namespaces=ATOM_NS).split()),
                "published": entry.findtext("atom:published", default="", namespaces=ATOM_NS),
                "updated": entry.findtext("atom:updated", default="", namespaces=ATOM_NS),
            }
    return fetched


def sync_archive(refresh: bool = False) -> int:
    identifiers = read_link_ids()
    cached = load_cache()
    to_fetch = identifiers if refresh else [identifier for identifier in identifiers if identifier not in cached]
    fetched = fetch_metadata(to_fetch) if to_fetch else {}
    missing = [identifier for identifier in to_fetch if identifier not in fetched]
    if missing:
        raise RuntimeError("arXiv returned no metadata for: " + ", ".join(missing))

    records = [
        fetched[identifier] if identifier in fetched else cached[identifier]
        for identifier in identifiers
    ]
    serialized = json.dumps(records, ensure_ascii=False, indent=2) + "\n"
    CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = CACHE_PATH.with_suffix(".json.tmp")
    temporary_path.write_text(serialized, encoding="utf-8")
    temporary_path.replace(CACHE_PATH)
    return len(records)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true", help="refresh cached metadata for every listed article")
    arguments = parser.parse_args()
    try:
        count = sync_archive(refresh=arguments.refresh)
    except (OSError, ValueError, RuntimeError) as error:
        print(f"arXiv sync failed: {error}", file=sys.stderr)
        return 1
    print(f"Synced metadata for {count} arXiv article(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
