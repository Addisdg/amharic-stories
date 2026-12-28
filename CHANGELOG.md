# Changelog

Notable changes for users and contributors. Date-based sections (the project has
no tagged releases yet); format follows Keep a Changelog (keepachangelog.com).

## 2026-12-28

### Content

- 40 classic Ethiopian folktales for children in Amharic, in three categories:
  ጥበብ ታሪኮች (wisdom tales, 20), እንስሳት ታሪኮች (animal tales, 14),
  መነሣ ታሪኮች (origin tales, 6).
- Texts are traditional folktales collected by Elizabeth Laird with the British
  Council and the Ethiopian Ministry of Education. Every story keeps a truthful
  `source` field; the footer carries full attribution. The complete collection
  and original audio remain at https://ethiopianfolktales.com.
- 🔊 "ማዳመጥ (listen)" links open the source site's audio index in a new tab.
  No stories or audio are mirrored or embedded, per the source's copyright terms.

### Site

- Catalog with hash-routed story reader (`#/story/<id>`), search across titles
  and story text (NFC-normalized), category filter chips, and a not-found view
  for malformed story URLs.
- Accessibility: visible focus outlines, `aria-pressed` chip state, corrected
  color contrast (WCAG) for muted text and links.
- Ethiopic-first typography (Noto Serif Ethiopic, Nyala fallback); playful
  storybook layout with gradient header and category-colored cards.

### Tooling (contributors)

- `scripts/validate_stories.py` — checks schema, the three-label category
  vocabulary, Ethiopic script, source attribution, unique ids, duplicate
  titles. Exit codes: 0 valid, 1 problems, 2 unusable input.
- Ingestion pipeline hardened: merged data is validated before it replaces
  `data/stories.json`; writes are atomic (temp file + `os.replace`); all file
  I/O is explicitly UTF-8; re-running a completed batch is a no-op; missing or
  malformed input exits 2 with an actionable message. Scripts are repo-relative
  and configurable via STORIES_JSON / INGEST_DIR / EXTRACTED_JSON.
- Crawler fix: entity decoding no longer lets `&rdquo` (without semicolon)
  shadow `&rdquo;`, which had left a stray `;` after right double quotes in
  crawled text. Production data was never affected.
- Tests: 18 stdlib-unittest regression tests — run
  `python3 -m unittest discover -s tests` from the repo root. Ingestion-script
  tests run the real scripts as subprocesses against temp-dir fixtures;
  production data is never touched by tests.
- CI: `.github/workflows/validate.yml` runs the validator, the unittest suite,
  and `node --check` on every push to main and pull request, with minimal
  permissions (`contents: read`).

### Deployment

- Live at https://addisdg.github.io/amharic-stories/ (GitHub Pages from main;
  ~30 s rebuild after push). Local preview: `python3 -m http.server 8000` —
  data is fetched at runtime, so `file://` will not work.