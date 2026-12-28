# scripts

All scripts are dependency-free (Python 3 stdlib only) and location-independent:
paths resolve relative to the repo, so they work from any working directory
and on any machine.

## validate_stories.py
Validates `data/stories.json` (default) or a file passed as argv[1].
Exit codes: 0 valid, 1 validation problems, 2 unusable input (missing file /
malformed JSON). Checks required fields (id, title_am, text_am, source,
category), the three-label Amharic category vocabulary, Ethiopic script in
text_am, ethiopianfolktales.com attribution, unique ids, duplicate titles.

## tests/ (project root)
Regression tests: `python3 -m unittest discover -s tests -v` from the repo root.
18 tests total:
- `test_validate_stories.py` (10): validator behavior with temporary fixtures
  (valid, missing category, empty fields, unknown category, duplicate ids,
  malformed JSON, missing file) plus the real data file through validation.
- `test_ingest_scripts.py` (6): the real add_18_stories.py / add_batch2_stories.py
  run as subprocesses against temp-dir fixtures via STORIES_JSON / EXTRACTED_JSON
  overrides — append behavior, idempotent reruns (no duplicate ids), missing-input
  exit code 2, validation gate blocking invalid merged data, chrome filtering.
  Production data is never touched.
- `test_crawl_folktales.py` (2): the crawler's pure text-cleanup helper strip() —
  named-entity decoding leaves no stray semicolons (regression), tag stripping and
  whitespace collapsing. No network involved.

## Ingestion safety
The add_* scripts validate the merged dataset (via validate_stories.py) BEFORE
replacing data/stories.json, and write atomically (temp file + os.replace), so a
failed run cannot corrupt or partially truncate production data. Missing or
malformed inputs exit 2 with an actionable message. Re-running after a successful
batch is a no-op ("nothing to add") because existing ids are skipped.

## Ingestion pipeline (crawl -> extract -> append)
1. `crawl_folktales.py [picks.json]` — fetches story pages from
   ethiopianfolktales.com (network required; 1s politeness delay per story).
   Input: picks file `{region: [slug, ...]}` (argv[1], e.g. picks_batch2.json).
   Output: `.ingest/extracted_batch2.json` (gitignored; raw research data is
   NOT committed).
2. `add_18_stories.py` / `add_batch2_stories.py` — append the curated PICKS
   to `data/stories.json`. Required input: the matching extracted JSON from
   step 1. These MUTATE production data — run deliberately, then validate.

### Path overrides (env vars)
- `STORIES_JSON` — target data file (default `<repo>/data/stories.json`)
- `INGEST_DIR` — directory for intermediates (default `<repo>/.ingest/`)
- `EXTRACTED_JSON` — exact extracted input/output file (overrides INGEST_DIR)

### add_audio_links.py
Already repo-relative (`Path(__file__).parent.parent`); no env overrides needed.
Stamps `audio_url`/`audio_note` fields onto every story pointing at the
source site's /voices/ page (audio there is organized by region, not per
story). MUTATES production data — run deliberately, then validate. A reachable
audio index does not prove every recording plays; verify spot samples.