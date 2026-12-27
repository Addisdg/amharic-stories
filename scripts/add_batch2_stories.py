#!/usr/bin/env python3
"""Append 12 Amharic folktales from ethiopianfolktales.com to stories.json (batch 2).

Stories are selected for regional diversity: batch 1 covered Afar, Amhara,
Benishangul-Gumuz, Gambela, Gurage, Harar, Sidama. Batch 2 covers the six
regions not yet represented: Oromia, Somalia, Tigray, Kafa, Omo, Wolayita.
All Amharic text is taken verbatim from the crawled source pages (no invented
content). Extraction: scripts/crawl_batch2.py -> scratch/extracted_batch2.json.
"""
import json, os, re, sys
from pathlib import Path

# Sibling module: used to validate merged data BEFORE it replaces production.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import validate_stories as vs  # noqa: E402

# Repo-relative defaults; override with env vars for flexibility.
REPO = Path(__file__).resolve().parent.parent
STORIES_JSON = Path(os.environ.get('STORIES_JSON', REPO / 'data' / 'stories.json'))
INGEST_DIR = Path(os.environ.get('INGEST_DIR', REPO / '.ingest'))
EXTRACTED = Path(os.environ.get('EXTRACTED_JSON', INGEST_DIR / 'extracted_batch2.json'))

# (slug, category, summary_en) — category uses the existing Amharic vocabulary
PICKS = [
    # Oromia
    ('fire-water-truth-and-lies', 'ጥበብ ታሪኮች',
     'Fire, Water, Truth and Lies set out together to find kingdoms of their own, but Lies schemes to break their harmony — and truth, though tested, proves the winner.'),
    ('the-man-who-grew-feathers', 'ጥበብ ታሪኮች',
     "A rich man's will favours one son with three stables of cows and gives the other a lone rooster; the tale's message: surplus wealth obliges you to think of others."),
    # Somalia
    ('how-the-dog-became-man-s-friend', 'መነሣ ታሪኮች',
     'An origin tale: when Adam came into the world the animals wondered what to make of the two-legged newcomer and sent a dog to speak with him — explaining why the dog remained man\u2019s friend.'),
    ('deya-ali-the-cheating-fox', 'እንስሳት ታሪኮች',
     'Deya Ali, the cheating fox, moves through a village of grief and trickery, offering to cure the dying — a Somali tale of deceit and its consequences.'),
    # Tigray
    ('the-donkey-who-brayed', 'እንስሳት ታሪኮች',
     'An expelled donkey keeps braying in the forest until a hyena finds and kills him; his dog companion\u2019s dry joke about the donkey\u2019s heart closes this Tigrayan animal tale.'),
    ('zeyta-hasebe-and-the-king', 'ጥበብ ታሪኮች',
     'Prophesied to take the throne, a boy is cast into the sea and raised by a humble couple; the prophecy runs its course and the son ultimately inherits the king\u2019s throne.'),
    # Kafa
    ('the-old-man-s-stick', 'ጥበብ ታሪኮች',
     'A dying father leaves his son nothing but a stick; discarded into a gorge it strikes a dead elephant, and the tusks make the son rich — a short Kafa tale of hidden fortune.'),
    ('the-cat-the-rat-and-the-cock', 'እንስሳት ታሪኮች',
     'A naive young rat falls for a beautiful white cat, ignoring her mother\u2019s warnings about the difference between friend and foe — a Kafa animal tale about appearances.'),
    # Omo
    ('the-clever-mongoose', 'እንስሳት ታሪኮች',
     'A cunning mongoose herds for his uncle the leopard and outwits everyone around him; an Omo Valley tale in which cleverness ends up enriching the mongoose.'),
    ('the-wizard-and-the-woman', 'ጥበብ ታሪኮች',
     'A wizard\u2019s prophecy sends a man to a river to marry the first woman he meet; obeying the wizard\u2019s strange instructions, the marriage follows — a brief Omo Valley tale of fate.'),
    # Wolayita
    ('how-the-tortoise-got-her-shell', 'መነሣ ታሪኮች',
     'Why the tortoise wears a shell: a Wolayita origin tale of a weak creature, of prayers heard by a just God, and of the exploited not being exploited.'),
    ('the-travellers-who-ate-the-donkey', 'ጥበብ ታሪኮች',
     'Four travellers, stranded and hungry, talk themselves into eating their donkey; the act that follows isolates one man from the community forever — a Wolayita cautionary tale.'),
]

AUDIO_URL = 'https://ethiopianfolktales.com/voices/'
AUDIO_NOTE = 'Listen to original narrations at ethiopianfolktales.com'

# English site-chrome that leaks into the AM body slice; never part of the tale.
CHROME_MARKERS = ('In the original voice', 'hear tales from',
                  'Ethiopian Folktales collected by', 'Website preserved',
                  'Listen ›', 'Narrated by')

def is_chrome(p):
    return any(m in p for m in CHROME_MARKERS)

def norm_para(t):
    """Collapse internal whitespace but keep intentional \n line breaks."""
    t = t.replace('\r', '')
    parts = t.split('\n')
    parts = [re.sub(r'[ \t]+', ' ', p).strip() for p in parts]
    return '\n'.join(p for p in parts if p)

def load_inputs():
    """Read extracted + production data with actionable errors; exit 2 on bad input."""
    if not EXTRACTED.exists():
        print(f'ERROR: extracted input not found: {EXTRACTED}\n'
              f'Rerun scripts/crawl_folktales.py to produce it, or point '
              f'EXTRACTED_JSON / INGEST_DIR at an existing extracted file '
              f'(see scripts/README.md).', file=sys.stderr)
        sys.exit(2)
    try:
        with open(EXTRACTED, encoding='utf-8') as f:
            ex = {r['slug']: r for r in json.load(f) if r.get('ok')}
        with open(STORIES_JSON, encoding='utf-8') as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError, KeyError) as e:
        print(f'ERROR: cannot read input ({EXTRACTED} / {STORIES_JSON}): {e}',
              file=sys.stderr)
        sys.exit(2)
    if not isinstance(data.get('stories'), list):
        print(f'ERROR: {STORIES_JSON} has no "stories" list', file=sys.stderr)
        sys.exit(2)
    return ex, data


def main():
    ex, data = load_inputs()
    existing_ids = {s['id'] for s in data['stories']}

    added, skipped = [], []
    for slug, category, summary in PICKS:
        if slug in existing_ids:
            skipped.append((slug, 'id already present'))
            continue
        r = ex.get(slug)
        if not r:
            skipped.append((slug, 'not in extracted data'))
            continue
        title_am = (r.get('title_am') or '').strip()
        title_en = (r.get('title_en') or '').strip()
        if title_en.endswith(' — Ethiopian Folktales'):
            title_en = title_en[: -len(' — Ethiopian Folktales')].strip()
        paras = [norm_para(p) for p in r['paras']
                 if norm_para(p) and not is_chrome(norm_para(p))]
        if not title_am or not paras:
            skipped.append((slug, 'missing title_am or empty text'))
            continue
        text_am = paras  # narrator credit is already the first extracted paragraph
        record = {
            'id': slug,
            'title_am': title_am,
            'title_en': title_en,
            'category': category,
            'summary_en': summary,
            'text_am': text_am,
            'source': f'Elizabeth Laird / British Council collection via ethiopianfolktales.com — {r["url"]}',
            'audio_url': AUDIO_URL,
            'audio_note': AUDIO_NOTE,
        }
        data['stories'].append(record)
        added.append(slug)

    if not added:
        print('nothing to add; production data left untouched')
        return

    # Safety gate: validate the merged dataset BEFORE it replaces production.
    problems = vs.validate_stories(data['stories'])
    if problems:
        print(f'ERROR: merged data failed validation; {STORIES_JSON} NOT written:',
              file=sys.stderr)
        for p in problems:
            print(' -', p, file=sys.stderr)
        sys.exit(1)

    # Atomic write: temp file in the same directory, then os.replace.
    tmp = STORIES_JSON.with_name(STORIES_JSON.name + '.tmp')
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')
    os.replace(tmp, STORIES_JSON)

    print(f'added {len(added)} stories: {added}')
    if skipped:
        print(f'skipped {len(skipped)}: {skipped}')
    print(f'total stories now: {len(data["stories"])}')

if __name__ == '__main__':
    main()
