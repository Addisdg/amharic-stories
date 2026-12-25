# AGENTS.md — amharic-stories

You are an agent pointed at this folder. This file is the map. Keep it small;
details live in the folders it points to.

## What this workspace is

A content-site-template project workspace for **amharic-stories**. Plain folders and
markdown; no framework, no vendor lock-in. Any model that can read files can
work here.

## Layout

| Folder | What goes there |
|---|---|
| 00-inbox/ | story ideas and requests; triage into the sequence |
| 01-research/ | step 1: sourced research, one note per story source |
| 02-draft/ | step 2: Amharic drafts before data/stories.json |
| 03-review/ | step 3: review notes; human approves, validator green |
| 90-archive/ | retired stories and scripts; nothing is deleted |
| assets/ | site runtime: app.js + style.css (served by Pages) |
| data/ | the catalog/shelf: stories.json (schema in SCHEMA.md) |
| scripts/ | validators and content helpers (run from project root) |

## Conventions

- One record per entity; kebab-case file names that survive being emailed alone.
- Every numbered step has a README stating input → output → check.
- Shelves are indexed: update the shelf `_CATALOG.md` in the same edit that adds a record.
- Never write into final-output folders without passing the step's check.

## How to work here

1. Read this file, then the README of the folder your question touches.
2. Read only the records you need — progressive disclosure beats loading everything.
3. After acting, leave the folder tidier: catalog updated, inbox emptied, archive used.

## Walk test

An agent with no memory of this project must be able to orient, act, and report
status from these files alone. If it can't, the structure is wrong — fix the files,
not the prompt.
