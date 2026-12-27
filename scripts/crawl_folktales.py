#!/usr/bin/env python3
"""Batch 2 crawler: extract verbatim Amharic text from ethiopianfolktales.com.

Companion to scripts/add_18_stories.py pattern. Regions NOT covered by batch 1:
Tigray, Oromia, Somalia, Kafa, Omo, Wolayita. Writes extracted_batch2.json to scratch.

Extraction contract (same fields the add-script expects):
  {slug, ok, title_am, title_en, paras: [...], narrator, url, region}
"""
import json, os, re, time, urllib.request, sys
from pathlib import Path

# Repo-relative default for extracted output; override with EXTRACTED_JSON env var.
REPO = Path(__file__).resolve().parent.parent
INGEST_DIR = Path(os.environ.get('INGEST_DIR', REPO / '.ingest'))
EXTRACTED_OUT = Path(os.environ.get('EXTRACTED_JSON', INGEST_DIR / 'extracted_batch2.json'))

UA = {'User-Agent': 'Mozilla/5.0 (personal learning project; low-volume crawl)'}
BASE = 'https://ethiopianfolktales.com'

def get(url, retries=3):
    for i in range(retries):
        try:
            req = urllib.request.Request(url, headers=UA)
            return urllib.request.urlopen(req, timeout=30).read().decode('utf-8', 'replace')
        except Exception as e:
            if i == retries - 1:
                raise
            time.sleep(2 * (i + 1))

def strip(t):
    t = re.sub(r'<[^>]+>', '', t)
    t = t.replace('&amp;', '&').replace('&quot;', '"').replace('&#39;', "'")
    t = t.replace('&nbsp;', ' ').replace('&lsquo;', '\u2018').replace('&rsquo;', '\u2019')
    t = t.replace('&ldquo;', '\u201c').replace('&rdquo', '\u201d').replace('&rdquo;', '\u201d')
    return re.sub(r'[ \t]+', ' ', t).strip()

def region_slugs(region):
    html = get(f'{BASE}/regions/{region}/')
    slugs = sorted(set(re.findall(r'href="/stories/([^/"]+)/"', html)))
    return slugs

def extract_story(slug, region):
    url = f'{BASE}/stories/{slug}/'
    html = get(url)
    rec = {'slug': slug, 'ok': False, 'region': region, 'url': url}
    # titles: header carries EN | AM side by side
    m = re.search(r'<h1[^>]*>(.*?)</h1>', html, re.S)
    head = strip(m.group(1)) if m else ''
    # h1 = "The Donkey who Brayedያናፋው አህያ" concatenated; split via h2 (AM) if present
    m2 = re.search(r'<h2[^>]*>(.*?)</h2>', html, re.S)
    title_am = strip(m2.group(1)) if m2 else ''
    # clean EN title from the <title> tag (strip site suffix)
    title_en = ''
    m3 = re.search(r'<title>(.*?)</title>', html, re.S)
    if m3:
        title_en = strip(m3.group(1)).replace(' — Ethiopian Folktales', '').strip()
    if not title_en:
        title_en = head
    # bodies: slice each language block precisely.
    # .body.en comes first, then .body.am, then .a11y — slice en up to the am marker
    # so EN paras never include AM text (and vice versa).
    def block(lang):
        start = html.find(f'<div class="body {lang}"')
        if start == -1:
            return ''
        if lang == 'en':
            end = html.find('<div class="body am"', start)
        else:
            end = html.find('<div class="a11y"', start)
        if end == -1:
            end = len(html)
        return html[start:end]
    def paras_of(lang):
        raw = re.findall(r'<p[^>]*>(.*?)</p>', block(lang), re.S)
        raw += re.findall(r'<li[^>]*>(.*?)</li>', block(lang), re.S)
        return [strip(p) for p in raw]
    am_ps = [p for p in paras_of('am') if p]
    en_ps = [p for p in paras_of('en') if p]
    # narrator line: first paragraph like "Narrator Unknown" / "Narrator: X" / Amharic equivalent
    narrator = ''
    for ps in (en_ps, am_ps):
        if ps and re.match(r'^(Narrator|ተ Narrator|Narrator:)', ps[0]):
            narrator = ps.pop(0)
            break
    rec.update({'ok': bool(title_am and am_ps), 'title_am': title_am,
                'title_en': title_en, 'paras': am_ps, 'paras_en': en_ps,
                'narrator': narrator})
    return rec

def main():
    picks_file = sys.argv[1] if len(sys.argv) > 1 else None
    if not picks_file:
        print('ERROR: no picks file given.\n'
              'Usage: crawl_folktales.py <picks.json>  '
              '(format: {region: [slug, ...]}, e.g. scripts/picks_batch2.json)',
              file=sys.stderr)
        sys.exit(2)
    try:
        with open(picks_file, encoding='utf-8') as f:
            picks = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        print(f'ERROR: cannot read picks file {picks_file}: {e}', file=sys.stderr)
        sys.exit(2)
    # picks: {region: [slug, ...]}
    out = []
    for region, slugs in picks.items():
        for slug in slugs:
            try:
                rec = extract_story(slug, region)
                out.append(rec)
                print(f"{'OK ' if rec['ok'] else 'BAD'} {region}/{slug}: "
                      f"title_am={rec.get('title_am','')[:40]!r} paras={len(rec.get('paras',[]))}",
                      flush=True)
            except Exception as e:
                out.append({'slug': slug, 'ok': False, 'region': region, 'error': str(e)})
                print(f"ERR {region}/{slug}: {e}", flush=True)
            time.sleep(1.0)  # politeness delay
    dest = EXTRACTED_OUT
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(dest.name + '.tmp')
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    os.replace(tmp, dest)
    ok = sum(1 for r in out if r.get('ok'))
    print(f"\nextracted {ok}/{len(out)} -> {dest}")

if __name__ == '__main__':
    main()
