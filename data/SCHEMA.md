# data/stories.json — schema

Top level: `{ "stories": [ ... ] }`

Story object fields:

- `id` (string, slug) — required. Used in the URL: `#/story/<id>`. Lowercase, hyphenated, ASCII.
- `title_am` (string) — required. Amharic title.
- `title_en` (string) — optional. English title.
- `category` (string) — required. Amharic category label; keep the vocabulary consistent
  across stories (suggested: እንስሳት ታሪኮች for animal tales, ጥበብ ታሪኮች for wisdom tales).
- `summary_en` (string) — optional. 1–2 sentence English summary for catalog cards.
- `text_am` (array of strings) — required. One entry per paragraph of the actual Amharic text.
- `moral_am` (string) — optional. The lesson/moral in Amharic, if the source provides one.
- `tags` (array of strings) — optional.
- `source` (string) — required for every story. Attribution + URL of where the text came from.

## Content rules (do not break these)

1. Never invent Amharic text. Every `text_am` must be real text found in a source.
2. Every story must carry a truthful `source`. Traditional folktale *plots* are public domain,
   but modern recordings/translations are someone's work — credit them.
3. Validate before shipping: JSON must parse, every story needs `id`, `title_am`, `text_am`, `source`.