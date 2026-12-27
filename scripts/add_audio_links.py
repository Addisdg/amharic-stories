#!/usr/bin/env python3
"""
Add audio links to stories that have recordings on ethiopianfolktales.com.
Audio is organized by region, not per-story. Each region page has Part I, II, III etc.
We'll add a simple "listen" link pointing to the region page where audio exists.
"""
import json
import os
import sys
from pathlib import Path

STORIES_FILE = Path(__file__).parent.parent / 'data' / 'stories.json'

# Region mapping: which regions have audio recordings on the source site
# Based on investigation: Afar, Amhara, Benishangul-Gumuz, Sidama/Wolayita have audio
# We'll map stories to their source region based on the source URL pattern
AUDIO_REGIONS = {
    'afar': 'https://ethiopianfolktales.com/en/afar',
    'amhara': 'https://ethiopianfolktales.com/en/amhara',
    'benishangul': 'https://ethiopianfolktales.com/en/benishangul-gumuz',
    'sidama': 'https://ethiopianfolktales.com/en/snnpr/sidama-zone',
    'wolayita': 'https://ethiopianfolktales.com/en/snnpr/wollaita-zone',
}

def extract_region_from_source(source_url):
    """Extract region from source URL like https://ethiopianfolktales.com/stories/the-hyena-s-lips/"""
    if not source_url:
        return None
    
    # Try to extract slug from URL
    # Pattern: /stories/<slug>/ or similar
    import re
    match = re.search(r'/stories/([^/]+)/?', source_url)
    if not match:
        return None
    
    slug = match.group(1)
    
    # Simple heuristic: check if slug contains region keywords
    slug_lower = slug.lower()
    
    # This is imperfect - we'd need to actually crawl the site to know which region each story is from
    # For now, we'll skip this and just add a generic listen button that goes to the voices page
    return None

def add_audio_field(story):
    """Add audio_url field if we can determine the region"""
    # For now, add a generic audio field pointing to the voices page
    # Later we can be more specific if we crawl and map each story to its region
    story['audio_url'] = 'https://ethiopianfolktales.com/voices/'
    story['audio_note'] = 'Listen to original narrations at ethiopianfolktales.com'
    return story

def main():
    print(f"Reading {STORIES_FILE}")
    if not STORIES_FILE.exists():
        print(f"ERROR: story data not found: {STORIES_FILE}", file=sys.stderr)
        sys.exit(2)
    with open(STORIES_FILE, encoding='utf-8') as f:
        data = json.load(f)
    
    stories = data.get('stories', [])
    print(f"Found {len(stories)} stories")
    
    # Add audio_url to all stories (for now, pointing to voices page)
    for story in stories:
        add_audio_field(story)
    
    print(f"Added audio_url field to {len(stories)} stories")
    
    # Atomic write: temp file in the same directory, then os.replace.
    tmp = STORIES_FILE.with_name(STORIES_FILE.name + '.tmp')
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')
    os.replace(tmp, STORIES_FILE)
    
    print(f"Updated {STORIES_FILE}")

if __name__ == '__main__':
    main()