#!/usr/bin/env python3
"""Append 18 diverse Amharic folktales from ethiopianfolktales.com to stories.json.

Stories are selected for regional and categorical diversity across the 13
Ethiopian regions catalogued on the source site. All Amharic text is taken
verbatim from the crawled source pages (no invented content).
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
EXTRACTED = Path(os.environ.get('EXTRACTED_JSON', INGEST_DIR / 'extracted.json'))

# (slug, category, summary_en) — category uses the existing Amharic vocabulary
PICKS = [
    # Afar
    ('the-crown-prince', 'ጥበብ ታሪኮች',
     'A wise king tests his only son with a series of riddles and tasks before naming him heir.'),
    ('brains-not-brawn', 'ጥበብ ታሪኮች',
     'Animals divide a hunt by strength until a small creature shows that brains beat brawn.'),
    ('the-clever-son', 'ጥበብ ታሪኮች',
     'A fifteen-year-old Afar boy outwits adults who underestimate him because of his age.'),
    # Amhara
    ('mother-ape-and-father-monkey', 'እንስሳት ታሪኮች',
     'An ape and a monkey marry and argue over food until a clever child restores fairness.'),
    ('the-robber', 'ጥበብ ታሪኮች',
     'A notorious robber is confronted with his own logic and learns the cost of his ways.'),
    ('sinzero', 'ጥበብ ታሪኮች',
     'Seven foolish children and their parents learn through a comic chain of mistakes.'),
    # Benishangul-Gumuz
    ('the-story-of-adiberga', 'ጥበብ ታሪኮች',
     'Beautiful Adiberga and her four brothers face cruelty, exile and eventual justice.'),
    ('the-monkey-and-the-honey', 'እንስሳት ታሪኮች',
     'A lion carrying honey is outsmarted by a monkey — a tale about greed and cleverness.'),
    ('the-origin-of-man-the-first-man-and-the-baboon-child', 'መነሣ ታሪኮች',
     'An origin tale explaining how the first man and the baboon-child came into the world.'),
    # Gambela (Nuer)
    ('how-the-dog-lost-her-voice', 'መነሣ ታሪኮች',
     'A Nuer origin tale of how the dog lost her voice when humans and dogs parted company.'),
    ('achok-and-his-mother', 'ጥበብ ታሪኮች',
     'Two Nuer step-cousins go fishing and learn a lesson about kindness and respect.'),
    ('the-magic-cow', 'ጥበብ ታሪኮች',
     'A widow\u2019s children are helped by a magical cow until stepmotherly envy interferes.'),
    # Gurage
    ('the-poor-man-and-the-gold-ring', 'ጥበብ ታሪኮች',
     'A poor man finds a gold ring and his honesty decides how his fortune turns out.'),
    ('the-riddles', 'ጥበብ ታሪኮች',
     'A poor man wins a rich man\u2019s daughter\u2019s hand by answering her riddles.'),
    # Harar
    ('abu-nawas-and-the-khadi', 'ጥበብ ታሪኮች',
     'The classic Harari joker Abu Nawas out-argues a qadi in a courtroom witticism.'),
    ('the-hyena-and-the-fox-1', 'እንስሳት ታሪኮች',
     'A hyena and a fox hunt for a house together; the fox\u2019s cleverness saves the day.'),
    # Sidama
    ('the-monkey-the-baboon-and-the-lion', 'እንስሳት ታሪኮች',
     'A Sidama animal tale in which a lion, baboon and monkey learn who really rules.'),
    ('queen-fura', 'መነሣ ታሪኮች',
     'Queen Fura, the Sidama queen, taught the people good character — an origin of leadership.'),
]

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
        paras = [norm_para(p) for p in r['paras'] if norm_para(p)]
        narrator = norm_para(r.get('narrator') or '')
        if not title_am or not paras:
            skipped.append((slug, 'missing title_am or empty text'))
            continue
        text_am = ([narrator] if narrator else []) + paras
        record = {
            'id': slug,
            'title_am': title_am,
            'title_en': title_en,
            'category': category,
            'summary_en': summary,
            'text_am': text_am,
            'source': f'Elizabeth Laird / British Council collection via ethiopianfolktales.com \u2014 {r["url"]}',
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