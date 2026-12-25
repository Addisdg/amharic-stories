# 02-draft

**Purpose:** Amharic drafts before they enter data/stories.json.

**Input:** 01-research notes

**Output:** one draft per story (title_am, text_am, source)

**Check:** scripts/validate_stories.py must pass before promotion to data/

Convention: one record per item; file names are kebab-case and self-describing.
When a record here changes state, update its line in the shelf `_CATALOG.md`.
