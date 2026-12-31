#!/usr/bin/env python3
"""Build the site's static pages from shared metadata and page content."""

from __future__ import annotations

import html
import json
from pathlib import Path
from urllib.parse import quote

from .paths import (
    ARXIV_CACHE_PATH,
    GALLERY_DIR,
    MANUSCRIPT_INDEX_PATH,
    PAGES_DIR,
    PREPRINTS_INDEX_PATH,
    ROOT,
)

GALLERY_IMAGE_SUFFIXES = {".avif", ".gif", ".jpeg", ".jpg", ".png", ".webp"}
ONION_BASE_URL = "http://tc6p7ubcckkbcqwz77a6qroy7zwopcryr5vkcgm4mpk6taym6atuhgyd.onion"
SITE_NAME = "Mathematical Apology"
OG_SITE_NAME = "Math"
DESCRIPTION = "Mathematical Apology"

NAVIGATION = (
    ("Home", "index.html", "index"),
    ("Pre-prints", "notes.html", "notes"),
    ("Articles", "archive.html", "archive"),
    ("Manuscripts", "manuscripts.html", "manuscripts"),
    ("Gallery", "gallery.html", "gallery"),
)

PAGES = {
    "index": {
        "file": "index.html",
        "title": "Math & other curiosities",
        "og_title": SITE_NAME,
        "canonical_path": "/",
        "description": DESCRIPTION,
        "styles": (),
        "scripts": (),
    },
    "notes": {
        "file": "notes.html",
        "title": "Pre-prints · Mathematical Apology",
        "og_title": "Pre-prints · Mathematical Apology",
        "canonical_path": "/notes.html",
        "description": DESCRIPTION,
        "styles": (
            "./assets/css/archive.css",
            "./assets/css/pdf-previews.css",
            "./assets/vendor/katex/katex.min.css",
            "./assets/css/math.css",
        ),
        "scripts": (
            "./assets/vendor/katex/katex.min.js",
            "./assets/vendor/katex/auto-render.min.js",
            "./assets/js/math.js",
            "./assets/js/pdf-previews.js",
            "./assets/js/preprints.js",
        ),
    },
    "archive": {
        "file": "archive.html",
        "title": "Archive · Mathematical Apology",
        "og_title": "Archive · Mathematical Apology",
        "canonical_path": "/archive.html",
        "description": DESCRIPTION,
        "styles": (
            "./assets/vendor/katex/katex.min.css",
            "./assets/css/math.css",
            "./assets/css/archive.css",
        ),
        "scripts": (
            "./assets/vendor/katex/katex.min.js",
            "./assets/vendor/katex/auto-render.min.js",
            "./assets/js/math.js",
        ),
    },
    "reading": {
        "file": "reading.html",
        "title": "Reading · Mathematical Apology",
        "og_title": "Reading · Mathematical Apology",
        "canonical_path": "/reading.html",
        "description": DESCRIPTION,
        "styles": (),
        "scripts": (),
    },
    "manuscripts": {
        "file": "manuscripts.html",
        "title": "Manuscripts · Mathematical Apology",
        "og_title": "Manuscripts · Mathematical Apology",
        "canonical_path": "/manuscripts.html",
        "description": "NOTE: These manuscripts are provided for study purposes only and may contain errors.",
        "styles": ("./assets/css/pdf-previews.css",),
        "scripts": ("./assets/js/pdf-previews.js",),
    },
    "gallery": {
        "file": "gallery.html",
        "title": "Gallery · Mathematical Apology",
        "og_title": "Gallery · Mathematical Apology",
        "canonical_path": "/gallery.html",
        "description": "A photo gallery by João Bertholino.",
        "styles": ("./assets/css/gallery.css",),
        "scripts": ("./assets/js/gallery.js",),
    },
}


def common_head(page: dict[str, object]) -> str:
    title = html.escape(str(page["title"]))
    og_title = html.escape(str(page["og_title"]))
    description = html.escape(str(page["description"]))
    url = html.escape(ONION_BASE_URL + str(page["canonical_path"]))
    styles = "\n".join(
        f'        <link rel="stylesheet" href="{html.escape(path)}" />'
        for path in page["styles"]
    )
    scripts = "\n".join(
        f'        <script defer src="{html.escape(path)}"></script>'
        for path in page["scripts"]
    )

    optional_assets = "\n".join(item for item in (styles, scripts) if item)
    if optional_assets:
        optional_assets = "\n" + optional_assets

    return f"""<!doctype html>
<html lang="en">
    <head>
        <meta charset="UTF-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <meta name="description" content="{description}" />
        <meta name="application-name" content="Math" />
        <meta name="robots" content="index, follow" />
        <meta name="referrer" content="no-referrer" />
        <meta name="format-detection" content="telephone=no" />
        <meta name="theme-color" content="#ffeef7" />
        <meta property="og:type" content="website" />
        <meta property="og:title" content="{og_title}" />
        <meta property="og:description" content="{description}" />
        <meta property="og:site_name" content="{OG_SITE_NAME}" />
        <meta property="og:locale" content="en_US" />
        <meta property="og:url" content="{url}" />
        <meta http-equiv="onion-location" content="{url}" />
        <title>{title}</title>
        <link rel="stylesheet" href="./style.css" />
        <link rel="icon" href="./assets/images/favicon.svg" type="image/svg+xml" />{optional_assets}
    </head>"""


def common_header(active_page: str) -> str:
    links = []
    for label, href, page_id in NAVIGATION:
        current = ' aria-current="page"' if page_id == active_page else ""
        links.append(f'                    <a href="./{href}"{current}>{label}</a>')
    nav = "\n".join(links)
    return f"""        <a class="skip-link" href="#main">Skip to content</a>
        <header class="site-header">
            <div class="container">
                <h1 class="site-title"><a href="./">João Bertholino</a></h1>
                <nav class="site-nav" aria-label="Main navigation">
{nav}
                </nav>
            </div>
        </header>"""


def render_arxiv_entries() -> str:
    if not ARXIV_CACHE_PATH.exists():
        return '<p class="page-intro">No articles archived yet.</p>'

    records = json.loads(ARXIV_CACHE_PATH.read_text(encoding="utf-8"))
    if not records:
        return '<p class="page-intro">No articles archived yet.</p>'

    entries = []
    for record in records:
        arxiv_id = str(record["id"])
        safe_id = "".join(
            character if character.isalnum() or character in "-_" else "-"
            for character in arxiv_id
        )
        title = html.escape(str(record["title"]))
        authors = ", ".join(str(author) for author in record.get("authors", []))
        authors = html.escape(authors)
        abstract = html.escape(str(record["summary"]))
        published = html.escape(str(record.get("published", ""))[:10])
        escaped_id = html.escape(arxiv_id, quote=True)
        abstract_url = f"https://arxiv.org/abs/{escaped_id}"
        pdf_url = f"https://arxiv.org/pdf/{escaped_id}"
        date_line = f'<p class="entry-meta">Submitted {published}</p>' if published else ""
        entries.append(
            f'''<article class="entry publication-entry arxiv-entry" id="arxiv-{safe_id}">
    {date_line}
    <h3><a href="{abstract_url}" rel="external noreferrer">{title}</a></h3>
    <p class="publication-authors">{authors}</p>
    <p class="publication-abstract-label">Abstract</p>
    <p>{abstract}</p>
    <p class="arxiv-link"><a href="{abstract_url}" rel="external noreferrer">arXiv abstract</a> · <a href="{pdf_url}" rel="external noreferrer">PDF</a></p>
</article>'''
        )
    return "\n".join(entries)


def render_pdf_entries(records: list[dict[str, object]], id_prefix: str, empty_message: str) -> str:
    if not records:
        return f'<p class="page-intro">{html.escape(empty_message)}</p>'

    entries = []
    for index, record in enumerate(records, start=1):
        title = html.escape(str(record["title"]))
        preview_url = html.escape(quote(str(record["preview"]), safe="/"), quote=True)
        preview_id = f"{id_prefix}-preview-{index}"
        updated = html.escape(str(record.get("updated", ""))[:10])
        date_line = f'<p class="entry-meta">Updated {updated}</p>' if updated else ""
        preview_markup = f'''<div class="pdf-preview" id="{preview_id}" hidden>
        <iframe data-src="{preview_url}" title="PDF preview: {title}" loading="lazy"></iframe>
    </div>'''
        controls_markup = f'''<div class="pdf-controls">
        <button class="pdf-link" type="button" aria-expanded="false" aria-controls="{preview_id}" data-preview-toggle>View preview in browser</button>
        <a class="pdf-link" href="{preview_url}" download>Download PDF</a>
    </div>'''
        entry_content = "\n    ".join(
            part for part in (date_line, f"<h3>{title}</h3>", preview_markup, controls_markup) if part
        )
        entries.append(
            f'<article class="entry pdf-entry" id="{id_prefix}-{index}">\n'
            f"    {entry_content}\n</article>"
        )
    return "\n".join(entries)


def render_preprint_entries() -> str:
    if not PREPRINTS_INDEX_PATH.exists():
        return '<p class="page-intro">No preprints available yet.</p>'
    index = json.loads(PREPRINTS_INDEX_PATH.read_text(encoding="utf-8"))
    records = index.get("items", [])
    if not records:
        return '<p class="page-intro">No preprints available yet.</p>'

    entries = []
    for number, record in enumerate(records, start=1):
        title = html.escape(str(record["title"]))
        preview_url = html.escape(quote(str(record["preview"]), safe="/"), quote=True)
        title_markup = f'<h3><a href="{preview_url}">{title}</a></h3>'

        authors = [html.escape(str(author)) for author in record.get("authors", [])]
        authors_markup = (
            f'<p class="publication-authors">{", ".join(authors)}</p>' if authors else ""
        )
        abstract = str(record.get("summary", "")).strip()
        abstract_markup = (
            f'<p class="publication-abstract-label">Abstract</p>'
            f'<p>{html.escape(abstract)}</p>'
            if abstract
            else ""
        )
        date = html.escape(str(record.get("date", ""))[:10])
        updated = html.escape(str(record.get("updated", ""))[:10])
        if date:
            date_line = f'<p class="entry-meta">Date {date}</p>'
        elif updated:
            date_line = f'<p class="entry-meta">Updated {updated}</p>'
        else:
            date_line = ""
        preview_id = f"preprint-preview-{number}"
        preview_markup = f'''<div class="pdf-preview" id="{preview_id}" hidden>
        <iframe data-src="{preview_url}" title="PDF preview: {title}" loading="lazy"></iframe>
    </div>'''
        controls_markup = f'''<div class="pdf-controls">
        <button class="pdf-link" type="button" aria-expanded="false" aria-controls="{preview_id}" data-preview-toggle>View preview in browser</button>
        <a class="pdf-link" href="{preview_url}" download>Download PDF</a>
    </div>'''
        entry_content = "\n    ".join(
            part for part in (date_line, title_markup, authors_markup, abstract_markup, preview_markup, controls_markup)
            if part
        )
        entries.append(
            f'<article class="entry publication-entry pdf-entry" id="preprint-{number}">\n'
            f"    {entry_content}\n</article>"
        )
    return "\n".join(entries)


def render_manuscript_entries() -> str:
    if not MANUSCRIPT_INDEX_PATH.exists():
        return '<p class="page-intro">No manuscript previews available yet.</p>'
    records = json.loads(MANUSCRIPT_INDEX_PATH.read_text(encoding="utf-8"))
    return render_pdf_entries(records, "manuscript", "No manuscript previews available yet.")


def render_gallery() -> str:
    if not GALLERY_DIR.exists():
        return '<p class="page-intro">No photo folders available yet.</p>'

    def images_in(folder: Path) -> list[Path]:
        return sorted(
            (
                path
                for path in folder.iterdir()
                if path.is_file() and path.suffix.casefold() in GALLERY_IMAGE_SUFFIXES
            ),
            key=lambda path: path.name.casefold(),
        )

    categories: list[tuple[str, list[Path]]] = []
    root_photos = images_in(GALLERY_DIR)
    if root_photos:
        categories.append(("Unsorted", root_photos))

    folders = sorted(
        (path for path in GALLERY_DIR.iterdir() if path.is_dir()),
        key=lambda path: path.name.casefold(),
    )
    for folder in folders:
        label = folder.name.replace("_", " ").replace("-", " ").strip()
        categories.append((label, images_in(folder)))

    if not categories:
        return '<p class="page-intro">No photo folders available yet.</p>'

    menu_buttons = []
    panels = []
    for index, (label, photos) in enumerate(categories, start=1):
        tab_id = f"gallery-tab-{index}"
        panel_id = f"gallery-panel-{index}"
        escaped_label = html.escape(label)
        selected = index == 1
        selected_attribute = "true" if selected else "false"
        tab_index = "0" if selected else "-1"
        hidden_attribute = "" if selected else " hidden"
        menu_buttons.append(
            f'<button class="gallery-menu-button" type="button" role="tab" '
            f'id="{tab_id}" aria-controls="{panel_id}" aria-selected="{selected_attribute}" '
            f'tabindex="{tab_index}" data-gallery-tab>{escaped_label}</button>'
        )

        figures = []
        for photo in photos:
            title = photo.stem.replace("_", " ").replace("-", " ").strip()
            escaped_title = html.escape(title)
            image_url = html.escape(quote(photo.relative_to(ROOT).as_posix(), safe="/"), quote=True)
            figures.append(
                f'''<figure class="gallery-item">
    <button class="gallery-photo-button" type="button" aria-label="View {escaped_title} larger" data-gallery-open data-src="{image_url}" data-title="{escaped_title}">
        <img src="{image_url}" alt="" loading="lazy" decoding="async" />
    </button>
    <figcaption>{escaped_title}</figcaption>
</figure>'''
            )
        panel_content = (
            '<div class="gallery-grid">\n' + "\n".join(figures) + "\n</div>"
            if figures
            else '<p class="page-intro">No photos in this folder yet.</p>'
        )
        panels.append(
            f'<section class="gallery-panel" role="tabpanel" id="{panel_id}" '
            f'aria-labelledby="{tab_id}" tabindex="0"{hidden_attribute}>\n'
            f"{panel_content}\n</section>"
        )

    return (
        '<div class="gallery-menus" role="tablist" aria-label="Photo folders" data-gallery-tabs>\n'
        + "\n".join(menu_buttons)
        + "\n</div>\n"
        + "\n".join(panels)
        + '''
<dialog class="gallery-lightbox" aria-label="Photo preview">
    <button class="gallery-lightbox-close" type="button" aria-label="Close photo preview" data-gallery-close>Close</button>
    <img class="gallery-lightbox-image" alt="" />
    <p class="gallery-lightbox-caption"></p>
</dialog>'''
    )


def build_page(page_id: str, page: dict[str, object]) -> str:
    content = (PAGES_DIR / f"{page_id}.html").read_text().rstrip()
    if page_id == "notes":
        content += "\n            " + render_preprint_entries()
    elif page_id == "archive":
        content += "\n            " + render_arxiv_entries()
    elif page_id == "manuscripts":
        content += "\n            " + render_manuscript_entries()
    elif page_id == "gallery":
        content += "\n            " + render_gallery()
    if content and not content[0].isspace():
        content = "            " + content
    main_attributes = 'id="main"'
    if page_id == "notes":
        revision = ""
        if PREPRINTS_INDEX_PATH.exists():
            revision = str(json.loads(PREPRINTS_INDEX_PATH.read_text()).get("revision", ""))
        main_attributes += f' data-preprints-revision="{html.escape(revision)}"'

    return (
        f"{common_head(page)}\n"
        "    <body>\n"
        f"{common_header(page_id)}\n"
        f'        <main class="container" {main_attributes}>\n'
        f"{content}\n"
        "        </main>\n"
        "    </body>\n"
        "</html>\n"
    )


def main() -> None:
    for page_id, page in PAGES.items():
        target = ROOT / str(page["file"])
        target.write_text(build_page(page_id, page))
        print(f"Built {target.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
