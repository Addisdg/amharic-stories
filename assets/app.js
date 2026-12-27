'use strict';
/*
 * የልጆች ታሪኮች — Amharic children's stories
 * Vanilla JS, no build step. Data lives in data/stories.json (see data/SCHEMA.md).
 * Routing: hash-based (#/story/<id>), so it works on any static host (GitHub Pages etc.).
 */

const state = { stories: [] };
let activeCategory = '';

/* Friendly emoji per category label (falls back to 📖 for any new label). */
const CATEGORY_EMOJI = {
  'ጥበብ ታሪኮች': '🦉',
  'እንስሳት ታሪኮች': '🦁',
  'መነሣ ታሪኮች': '🌄',
};

/* Tiny DOM helper: el(tag, attrs, ...children). attrs keys: text, class, or real attributes. */
function el(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k === 'text') node.textContent = v;
    else if (k === 'class') node.className = v;
    else node.setAttribute(k, v);
  }
  for (const c of children) node.append(typeof c === 'string' ? document.createTextNode(c) : c);
  return node;
}

async function init() {
  try {
    const res = await fetch('data/stories.json', { cache: 'no-cache' });
    if (!res.ok) throw new Error('HTTP ' + res.status);
    const data = await res.json();
    state.stories = Array.isArray(data) ? data : (data.stories || []);
  } catch (err) {
    console.error('Could not load stories:', err);
    const app = document.getElementById('app');
    app.textContent = '';
    app.append(el('p', { class: 'empty' }, 'ታሪኮችን መጫን አልተቻለም · failed to load stories'));
    return;
  }
  document.getElementById('search').addEventListener('input', () => {
    // Searching from a story page should take you back to the filtered catalog.
    if (location.hash.startsWith('#/story/')) location.hash = '#/';
    else render();
  });
  window.addEventListener('hashchange', render);
  render();
}

function render() {
  const app = document.getElementById('app');
  app.textContent = '';
  if (location.hash.startsWith('#/story/')) {
    // decodeURIComponent throws URIError on malformed input like #/story/%E0%A4%A.
    // Treat an undecodable id as "not found" instead of blanking the page.
    let id = null;
    try {
      id = decodeURIComponent(location.hash.slice('#/story/'.length));
    } catch (e) {
      id = null;
    }
    renderStory(app, id);
  } else {
    renderCatalog(app);
  }
  window.scrollTo(0, 0);
}

/* Unicode NFC normalization so composed/decomposed Amharic input matches alike. */
function nfc(s) {
  return (s || '').normalize('NFC');
}

function renderCatalog(app) {
  document.title = "የልጆች ታሪኮች — Amharic Children's Stories";
  const q = nfc((document.getElementById('search').value || '').trim().toLowerCase());
  const cats = [...new Set(state.stories.map(s => s.category).filter(Boolean))].sort();

  if (state.stories.length) {
    const chips = el('div', { class: 'chips' });
    const mkChip = (label, value, emoji) => {
      const selected = activeCategory === value;
      const b = el('button', {
        class: 'chip' + (selected ? ' active' : ''),
        type: 'button',
        'aria-pressed': selected ? 'true' : 'false',
      }, emoji ? emoji + ' ' + label : label);
      b.addEventListener('click', () => { activeCategory = value; render(); });
      return b;
    };
    chips.append(mkChip('ሁሉም (all)', '', '📚'));
    for (const c of cats) chips.append(mkChip(c, c, CATEGORY_EMOJI[c] || '📖'));
    app.append(chips);
  }

  const matches = state.stories.filter(s => {
    if (activeCategory && s.category !== activeCategory) return false;
    if (!q) return true;
    const hay = nfc([s.title_am, s.title_en, s.category, s.summary_en,
      Array.isArray(s.text_am) ? s.text_am.join(' ') : s.text_am,
      ...(s.tags || [])].filter(Boolean).join(' ').toLowerCase());
    return hay.includes(q);
  });

  if (!state.stories.length) {
    app.append(el('p', { class: 'empty' }, 'ታሪኮች በመሰብሰብ ላይ ናቸው… · the collection is being filled in'));
    return;
  }
  if (!matches.length) {
    app.append(el('p', { class: 'empty' }, 'ምንም ታሪክ አልተገኘም · no stories match'));
    return;
  }

  const grid = el('div', { class: 'grid' });
  const catIndex = new Map(cats.map((c, i) => [c, i]));
  for (const s of matches) {
    const card = el('article', { class: 'story-card cat-' + (catIndex.has(s.category) ? catIndex.get(s.category) : 0) });
    const titleLink = el('a', { href: '#/story/' + encodeURIComponent(s.id) }, s.title_am || '(untitled)');
    card.append(el('h2', {}, el('span', { class: 'card-emoji', 'aria-hidden': 'true' }, CATEGORY_EMOJI[s.category] || '📖'), ' ', titleLink));
    if (s.title_en) card.append(el('p', { class: 'title-en' }, s.title_en));
    if (s.category) card.append(el('span', { class: 'chip' }, s.category));
    if (s.summary_en) card.append(el('p', { class: 'summary' }, s.summary_en));
    grid.append(card);
  }
  app.append(grid);
}

function renderStory(app, id) {
  const s = state.stories.find(x => x.id === id);
  if (!s) {
    document.title = 'not found — የልጆች ታሪኮች';
    app.append(el('div', { class: 'story-view' },
      el('a', { class: 'backlink', href: '#/' }, '← ወደ ታሪኮች (back)'),
      el('p', { class: 'empty' }, 'ይቅርታ፣ ይህ ታሪክ አልተገኘም። · sorry, story not found')));
    return;
  }

  document.title = (s.title_am || '') + ' — የልጆች ታሪኮች';
  const view = el('div', { class: 'story-view' });
  view.append(el('a', { class: 'backlink', href: '#/' }, '← ወደ ታሪኮች (back)'));
  view.append(el('h1', {}, s.title_am || ''));
  if (s.title_en) view.append(el('p', { class: 'title-en' }, s.title_en));

  // Add audio listen button if available
  if (s.audio_url) {
    const listenBtn = el('a', { 
      class: 'listen-link',
      href: s.audio_url,
      target: '_blank',
      rel: 'noopener'
    }, '🔊 ማዳመጥ (listen to original narration)');
    view.append(listenBtn);
  }

  const paras = Array.isArray(s.text_am) ? s.text_am : String(s.text_am || '').split(/\n\s*\n/);
  const body = el('div', { class: 'story-body' });
  for (const p of paras) if (p && p.trim()) body.append(el('p', {}, p.trim()));
  view.append(body);

  if (s.moral_am) {
    view.append(el('div', { class: 'moral' },
      el('h2', {}, 'የታሪኩ ትምህርት (the story\'s lesson)'),
      el('p', {}, s.moral_am)));
  }
  if (s.source) view.append(el('p', { class: 'source' }, 'ምንጭ / source: ' + s.source));
  app.append(view);
}

init();