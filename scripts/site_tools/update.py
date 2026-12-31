#!/usr/bin/env python3
"""Update arXiv metadata and rebuild the static pages."""

from __future__ import annotations

import argparse
import sys

from .build import main as build_site
from .sync_arxiv import sync_archive
from .sync_manuscripts import sync_manuscripts
from .sync_preprints import sync_preprints


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true", help="refresh cached metadata for every listed article")
    arguments = parser.parse_args()
    try:
        count = sync_archive(refresh=arguments.refresh)
        manuscript_count = sync_manuscripts()
        preprint_count = sync_preprints()
    except (OSError, ValueError, RuntimeError) as error:
        print(f"Site update stopped: {error}", file=sys.stderr)
        return 1
    print(f"Loaded metadata for {count} arXiv article(s).")
    print(f"Prepared {manuscript_count} manuscript PDF preview(s).")
    print(f"Indexed {preprint_count} pre-print PDF(s).")
    build_site()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
