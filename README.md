# Islamic Database

A local, offline-first study base built from the Qur'an and the authentic hadith,
covering every track that was requested in `history.md`:

1. A Qur'an and hadith retrieval app with a web interface.
2. A verified Qur'an and hadith dataset, tabulated and searchable.
3. `data/bedtime.md`, a children's book sourced verse by verse.
4. `src/tree/`, a vertical chronological tree of creation.
5. Verse by verse recitation audio, copyright free.
6. The Qur'an in the ten most spoken languages.
7. Verse by verse English audio.
8. Bilingual verse videos.

Nothing here calls a generative model at runtime. Answers are quotations with
references, the tree quotes its sources, and the videos display the text of the
verse and its translation.

---

## What is in the directory

```
data/
  Quran_DB.csv               6,236 ayat: Arabic, four English translations,
                             juz, hizb, revelation place, topic
  bedtime.md                 the children's book
  sources.md                 where the corpus came from
  hadith/hadith_DB.csv       the searchable hadith corpus (123,595 rows),
                             decompressed, used by the index
  hadith/hadith_DB.csv.gz    the same corpus, compressed
  hadith/editions/           one clean numbering per book, Arabic and English,
                             used wherever an exact citation is shown
  translations/              ten languages, 6,236 ayat each, plus manifest
assets/
  audio/Al-Husary_Murattal_128kbps/   6,236 recitation files (SSSAAA.mp3)
  audio/tts_en/saheeh/       6,236 English readings, same naming
  visuals/                   cinematic stills used as video backgrounds
  movies/                    looping background clips used by the shorts
  fonts/                     Amiri, Scheherazade, Noto Naskh, Nastaliq,
                             Bengali, Devanagari, Chinese, Cormorant, Reem Kufi
  video/                     one MP4 per surah
indexes/
  rag/                       TF-IDF matrices and metadata, rebuilt on demand
  chroma/                    legacy vector store
src/
  rag/                       index builder, retriever, answerer, server
  pipeline/                  downloaders, TTS, video renderer, verifiers
  tree/                      the vertical tree of creation
web/                         the search interface
archive/                     retired vector stores and scratch data
```

---

## Running it

```bash
# build the indices (needs scikit-learn and joblib)
python3 src/rag/rag_index.py

# serve the app and the tree
python3 src/rag/server.py --port 8000
```

Then open:

- `http://127.0.0.1:8000/` for search
- `http://127.0.0.1:8000/tree` for the tree of creation

The tree also opens directly as a file: `src/tree/index.html`.

Everything after the index build works offline, including the audio, which is
served from the local files with range requests so it can be scrubbed.

---

## The tree

`src/tree/build_tree.py` generates `src/tree/index.html` from `src/tree/tree_data.py`.

- Eight chronological eras, root at the top, descendants branching downward.
- Pre Adam material sits at the top, and the order of creation is visible as you
  read down the page.
- Era bands carry the chronology where the texts give order but not descent.
- Era names pop up on hover from the left rail, with the era's note.
- Names stay visible at every zoom level, and the layout collapses eras so the
  whole shape is not cluttered.
- Clicking a name zooms out to the whole tree and opens the side panel, keeping
  the current view for when the panel closes.
- The side panel shows the actual Arabic and English of every cited verse and the
  text of every cited hadith, with its book, number and grading.
- A golden pulse walks the creation order, one entry after another, and fades so
  that at the end of a cycle the whole sequence is visible at once.

Every Qur'an reference is validated against `data/Quran_DB.csv` at build time. If one
ayah is missing, the build fails instead of shipping a dead link. The build
currently validates 494 verses and 28 hadith citations across 86 entries.

The lineage table `src/tree/islamic-figures-lineage-hadith.csv` is generated from the
same data and records each figure, its ancestor, its era and its references.

---

## The retrieval app

Two TF-IDF indices are built once and loaded on demand:

| index | documents | notes |
|---|---|---|
| Qur'an | 6,236 | English translation plus surah, topic and reference |
| Hadith | 90,615 | reports with English text, grading and narrator |

TF-IDF was chosen over a neural embedding model on purpose: it is deterministic,
needs no model download, and scripture retrieval depends on exact wording.

Answers at `/api/ask` are extractive. They quote the verses and reports that were
retrieved and attach each reference. No interpretation is generated, which is the
failure mode that matters most for this corpus.

Only the well known collections are returned by default. The corpus also contains
other compilations (Nahj al-Balagha, Al Kafi and others); those are indexed but
filtered out of results so that a search for "patience" cannot present a
non canonical source as an authentic hadith.

### API

```
GET /api/search?q=mercy&type=all&limit=8
GET /api/ask?q=mercy
GET /api/verse?s=1&a=1        Arabic, English, ten languages, audio paths
GET /api/stats
GET /media/ar/001001.mp3      range requests supported
```

---

## The book

`data/bedtime.md` holds 24 readings. Each has the telling, the Qur'an in Arabic and
English, a hadith where one applies, and something to do before sleep.

`src/pipeline/verify_bedtime.py` checks all 35 Qur'an citations and all 18 hadith
citations, and rewrites the Arabic from `data/Quran_DB.csv` so the text in the book
cannot drift from the corpus. It currently reports zero missing references.

---

## Audio and video

- Recitation: Al-Husary murattal, verse by verse, from everyayah.com, which
  publishes the recording freely. Naming is `SSSAAA.mp3`.
- English: `en-US-AndrewMultilingualNeural` through edge-tts, one file per ayah,
  generated once and stored locally.
- Video: `src/pipeline/render_videos.py` builds one MP4 per surah. Each ayah is a
  segment: Arabic recitation, pause, English reading, pause. The picture is a
  local still with the Arabic verse and its translation drawn over it, shaped by
  HarfBuzz so the Arabic joins correctly. Long verses are paginated instead of
  being shrunk to illegibility.

Render a single surah to check:

```bash
python3 src/pipeline/render_videos.py --surah 1
```

`src/pipeline/orchestrate.py` renders each surah as soon as its English audio is
complete, which lets the audio pass and the video pass overlap.

---

## Pipelines

```bash
python3 src/pipeline/download_audio.py            # recitation, resumable
python3 src/pipeline/download_translations.py     # ten languages
python3 src/pipeline/download_hadith.py           # citation editions
python3 src/pipeline/download_fonts.py            # scripts for every language
python3 src/pipeline/tts_verses.py                # English per verse, resumable
python3 src/pipeline/verify_bedtime.py            # check the book
python3 src/pipeline/render_videos.py             # video
```

All downloaders skip work that already exists, so they can be stopped and
restarted without losing progress.

---

## Sources and licences

- Qur'an text and translations: Al Quran Cloud, public editions. Saheeh
  International is used for the primary English column.
- Hadith corpus: published collections as assembled in `hadith_DB.csv`. Exact
  citation editions from fawazahmed0/hadith-api.
- Recitation: everyayah.com, Al-Husary murattal, distributed freely there.
- Fonts: Google Fonts, SIL Open Font Licence, listed with their uses in
  `assets/fonts/manifest.json`.
- Visuals: generated for this project.

No source text has been rewritten. Where a report's grading is disputed, the entry
says so rather than presenting it as settled.

---

## Verification

Run these to confirm the state of the repository:

```bash
python3 src/pipeline/check_all.py        # inventory: every track, pass or fail
python3 src/tree/build_tree.py           # validates every reference, rebuilds the page
python3 src/pipeline/verify_bedtime.py   # validates the book
python3 -m compileall -q src/rag src/pipeline src/tree
curl -s localhost:8000/api/stats
```

## Current state

Everything in this repository is built and checked on disk:

| item | count | size |
|---|---|---|
| Qur'an verses | 6,236 | 5.4 MB |
| Recitation files | 6,236 | 2.7 GB together with the English readings |
| English readings | 6,236 | included above |
| Translation languages | 10 | 44 MB |
| Hadith reports indexed | 90,615 | 209 MB index |
| Tree entries | 86 (494 verses, 28 hadith) | 352 KB page |
| Book chapters | 24 | 46 KB |
| Surah videos | 114 | 3.9 GB |

`python3 src/pipeline/check_all.py` prints the same table as a pass or fail list.

## Notes

- Audio and video are large, so they are not tracked by git. Everything needed to
  rebuild them is in `src/pipeline/`.
- Rendering writes per ayah segments under `assets/video/_segments`. They are safe to
  delete once the surah files exist, and they make a re-render instant.
