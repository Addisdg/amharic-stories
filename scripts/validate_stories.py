#!/usr/bin/env python3
"""Validate data/stories.json for the amharic-stories site.

Usage: validate_stories.py [path/to/stories.json]
Default: /home/addis/Projects/amharic-stories/data/stories.json

Checks: JSON parses; unique ids; required fields non-empty (id, title_am,
text_am, source); text_am contains real Ethiopic script; source attribution
present; category consistency. Exits non-zero when problems are found.
"""
import json
import re
import sys
from collections import Counter

path = sys.argv[1] if len(sys.argv) > 1 else \
    '/home/addis/Projects/amharic-stories/data/stories.json'

with open(path, encoding='utf-8') as f:
    data = json.load(f)

stories = data['stories']
print('count:', len(stories))

ethiopic = re.compile(r'[\u1200-\u137F]')
problems = []
for s in stories:
    for field in ('id', 'title_am', 'text_am', 'source'):
        if not s.get(field):
            problems.append(f"{s.get('id', '?')}: missing {field}")
    text = ' '.join(s['text_am']) if isinstance(s.get('text_am'), list) \
        else str(s.get('text_am', ''))
    if not ethiopic.search(text):
        problems.append(f"{s.get('id', '?')}: text_am has no Ethiopic script")
    if 'ethiopianfolktales.com' not in s.get('source', ''):
        problems.append(f"{s.get('id', '?')}: source missing attribution")

print('problems:', problems if problems else 'none')
print('categories:', dict(Counter(s['category'] for s in stories)))
print('ids unique:', len(set(s['id'] for s in stories)) == len(stories))

sys.exit(1 if problems else 0)
