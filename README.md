# የልጆች ታሪኮች — Amharic Children's Stories

A static website collecting classic Ethiopian folktales for children, in Amharic.
No build step: plain HTML/CSS/JS, deployable to any static host (GitHub Pages, Netlify Drop, ...).

## Run locally

    cd <this repo>
    python3 -m http.server 8000
    # open http://localhost:8000

(Data is fetched at runtime, so it must be served over http, not opened as file://.)

## Validate & test

    python3 scripts/validate_stories.py        # exit 0 valid, 1 problems, 2 bad input
    python3 -m unittest discover -s tests -v  # 16 regression tests
    node --check assets/app.js                 # JS syntax (optional; node not required elsewhere)

## CI

`.github/workflows/validate.yml` runs the same three checks (story validation,
unittest suite, `node --check`) on every push to main and pull request, with
minimal permissions (contents: read) and no deploy side effects.

## Structure

- `index.html` — shell (header, search box, footer attribution)
- `assets/app.js` — catalog + hash-routed story reader, search & category filter
- `assets/style.css` — Ethiopic-first typography (Noto Serif Ethiopic, Nyala fallback)
- `data/stories.json` — the content; schema in `data/SCHEMA.md`

## Content sourcing

Story texts are traditional Ethiopian folktales collected by Elizabeth Laird with the
British Council and the Ethiopian Ministry of Education; full collection + audio at
https://ethiopianfolktales.com. Attribution is kept per story in the `source` field
and in the site footer.