# Personal website

The site is static. Edit source files in the folders below; root-level HTML
files are generated for GitHub Pages and should not be edited by hand.

## Project layout

- `content/pages/` contains editable page content.
- `content/data/` contains arXiv links and generated content indexes.
- `scripts/site_tools/` contains the site builder and content update logic.
- `scripts/*.py` contains the command-line entry points.
- `assets/css/`, `assets/js/`, and `assets/images/` group site assets by type.
- `assets/vendor/` contains third-party assets such as KaTeX.
- `gallery/`, `preprints/`, and `manuscripts/source/` contain files added to the site.
- `manuscripts/previews/` contains generated PDF previews.

## Update an arXiv article

Add one arXiv abstract or PDF URL per line to `content/data/archive-links.txt`.
Blank lines and lines beginning with `#` are ignored. Then run:

```sh
python3 scripts/update_site.py
```

The updater fetches metadata for new articles, saves a local cache in
`content/data/arxiv-cache.json`, and rebuilds the site. Existing metadata is
reused, so rebuilding does not need to contact arXiv. To refresh the cached
metadata for all listed articles, run:

```sh
python3 scripts/update_site.py --refresh
```

If an arXiv request fails, the update stops before rewriting the generated
pages. The error includes the source line for invalid links.

## Add a pre-print PDF

Put `.pdf` files in `preprints/` and run `python3 scripts/update_site.py`.
The Pre-prints page lists them newest first. By default, each PDF uses its
filename as the title. To show a title, authors, date, and abstract, add a
sidecar JSON file with the same name and a `.json` extension. For example,
`my-paper.pdf` can have a `my-paper.json` file containing:

```json
{
  "title": "My paper title",
  "authors": ["Your Name"],
  "date": "2026-12-30",
  "abstract": "A short abstract for the preprint."
}
```

Each entry provides a browser preview and a PDF download link. Pre-print
metadata comes from these local files and does not depend on arXiv. The
generated index is `content/data/preprints-index.json`.

## Add manuscript PDF previews

Put `.xopp` or `.pdf` files in `manuscripts/source/`. Run the site updater to
prepare browser-friendly PDFs and rebuild the pages:

```sh
python3 scripts/update_site.py
```

The Manuscripts tab embeds only PDF previews and provides controls to view or
download the PDF. Source `.xopp` files are exported through Xournal++; source
PDFs are copied directly. Xournal++ must be installed and available as
`xournalpp` when a `.xopp` file is added or changed. Preview PDFs are written
to `manuscripts/previews/` and indexed in
`content/data/manuscripts-index.json`.

## Add gallery photos

Create a subfolder inside `gallery/` for each photo group and put `.jpg`,
`.jpeg`, `.png`, `.webp`, `.avif`, or `.gif` files in it. The build discovers
subfolders automatically and uses each folder name for its menu. Photos in a
folder appear only in that folder's menu. Captions use each filename without
its extension, with underscores and hyphens shown as spaces. Run
`python3 scripts/build_site.py` after adding photos or folders. An empty folder
needs a `.gitkeep` file to be included in Git. The Pages workflow rebuilds the
gallery automatically on each deployment.

## Edit page content

Edit the relevant `content/pages/*.html` file, then regenerate the pages with:

```sh
python3 scripts/build_site.py
```

Keep shared metadata, navigation, and header changes in
`scripts/site_tools/build.py`. Article records are rendered from the cached
metadata; do not edit generated article markup in `archive.html` by hand.
