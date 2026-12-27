#!/usr/bin/env python3
"""Validate data/stories.json for the amharic-stories site.

Usage: validate_stories.py [path/to/stories.json]
Default: <repo>/data/stories.json (resolved relative to this script, so it
works from any working directory and on any machine).

Exit codes: 0 = valid, 1 = validation problems found, 2 = unusable input
(missing file, malformed JSON, wrong top-level shape).

Checks: JSON parses; every story has the required schema fields non-empty
(id, title_am, text_am, source, category); category uses the known three-label
Amharic vocabulary; text_am contains real Ethiopic script; source attribution
present; ids unique; no duplicate titles.
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

# Default data file: repo-relative, never machine-specific.
DEFAULT_STORIES = Path(__file__).resolve().parent.parent / 'data' / 'stories.json'

REQUIRED_FIELDS = ('id', 'title_am', 'text_am', 'source', 'category')

# The site's controlled vocabulary for category (data/SCHEMA.md). Never invent
# new labels; extend this tuple only with a deliberate schema change.
KNOWN_CATEGORIES = ('ጥበብ ታሪኮች', 'እንስሳት ታሪኮች', 'መነሣ ታሪኮች')

ETHIOPIC = re.compile(r'[\u1200-\u137F]')


def story_text(story):
    """Flatten text_am (list of paragraphs or a plain string) to one string."""
    text = story.get('text_am')
    if isinstance(text, list):
        return ' '.join(str(p) for p in text)
    return str(text or '')


def validate_stories(stories):
    """Return a list of actionable problem strings (empty = valid)."""
    problems = []
    if not isinstance(stories, list):
        return ['stories is not a list']
    for i, s in enumerate(stories):
        if not isinstance(s, dict):
            problems.append(f'story #{i}: not an object')
            continue
        sid = s.get('id') or f'#{i}'
        for field in REQUIRED_FIELDS:
            value = s.get(field)
            if isinstance(value, str):
                value = value.strip()
            if not value:
                problems.append(f'{sid}: missing or empty required field "{field}"')
        category = s.get('category')
        if category and category not in KNOWN_CATEGORIES:
            problems.append(
                f'{sid}: unknown category {category!r} '
                f'(expected one of {KNOWN_CATEGORIES})')
        if not ETHIOPIC.search(story_text(s)):
            problems.append(f'{sid}: text_am has no Ethiopic script')
        source = s.get('source') or ''
        if 'ethiopianfolktales.com' not in source:
            problems.append(f'{sid}: source missing ethiopianfolktales.com attribution')

    ids = [s.get('id') for s in stories if isinstance(s, dict)]
    dup_ids = [i for i, n in Counter(ids).items() if n > 1]
    if dup_ids:
        problems.append(f'duplicate story ids: {dup_ids}')
    titles = [s.get('title_am') for s in stories if isinstance(s, dict) and s.get('title_am')]
    dup_titles = [t for t, n in Counter(titles).items() if n > 1]
    if dup_titles:
        problems.append(f'duplicate Amharic titles: {dup_titles}')
    return problems


def main(argv):
    path = Path(argv[1]) if len(argv) > 1 else DEFAULT_STORIES
    try:
        with open(path, encoding='utf-8') as f:
            data = json.load(f)
    except OSError as e:
        print(f'ERROR: cannot read {path}: {e}', file=sys.stderr)
        return 2
    except json.JSONDecodeError as e:
        print(f'ERROR: {path} is not valid JSON: {e}', file=sys.stderr)
        return 2

    stories = data.get('stories') if isinstance(data, dict) else data
    if stories is None:
        print(f'ERROR: {path} has no "stories" key and is not a bare list', file=sys.stderr)
        return 2

    print(f'file: {path}')
    print('count:', len(stories))
    problems = validate_stories(stories)
    if problems:
        print('problems:')
        for p in problems:
            print(' -', p)
    else:
        print('problems: none')
    print('categories:', dict(Counter(s.get('category') for s in stories if isinstance(s, dict))))
    print('ids unique:', len({s.get('id') for s in stories if isinstance(s, dict)}) == len(stories))
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
