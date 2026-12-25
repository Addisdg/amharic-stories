# Batch 2 research note — six uncovered regions (2026-12-25)

Source: ethiopianfolktales.com (Elizabeth Laird / British Council collection,
recorded 1997–2001; site preserved/rebuilt 2026 by Gareth Cromie).

Batch 1 covered Afar, Amhara, Benishangul-Gumuz, Gambela, Gurage, Harar, Sidama.
Batch 2 targets the six regions with no coverage yet, 2 stories each:

| Region   | Stories                                                        |
|----------|----------------------------------------------------------------|
| Oromia   | fire-water-truth-and-lies, the-man-who-grew-feathers          |
| Somalia  | how-the-dog-became-man-s-friend, deya-ali-the-cheating-fox    |
| Tigray   | the-donkey-who-brayed, zeyta-hasebe-and-the-king              |
| Kafa     | the-old-man-s-stick, the-cat-the-rat-and-the-cock             |
| Omo      | the-clever-mongoose, the-wizard-and-the-woman                 |
| Wolayita | how-the-tortoise-got-her-shell, the-travellers-who-ate-the-donkey |

Category balance after batch 2: ጥበብ 20 / እንስሳት 14 / መነሣ 6 (40 total).
Two new origin tales (መነሣ) added to the previously thin category.

Method: scripts/crawl_folktales.py (verbatim extraction of the AM body block,
EN/AM slices kept separate, narrator credit + explanation <li> captured,
site chrome filtered); scripts/picks_batch2.json holds the selection;
scripts/add_batch2_stories.py merges into data/stories.json.

Rules honoured: no invented Amharic — every text_am paragraph is verbatim from
the source page; every story keeps a truthful source URL; no audio mirrored
(audio_url points at the source site's /voices/ index only).
