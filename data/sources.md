# Where the data came from

This is the comparison that was requested when the corpus was being chosen, kept
here so the reasoning does not get lost.

## The datasets that were considered

| Source | Format | Contents | Best for | Link |
|---|---|---|---|---|
| bzekeria/quran_dataset | CSV, JSON | Surah, ayah and juz structure, 114 surah files | Simple verse tables | https://github.com/bzekeria/quran_dataset |
| hablullah/data-quran | CSV, JSON, SQL | Open Qur'an dataset with translations | Database work | https://github.com/hablullah/data-quran |
| QURAN-NLP | CSV | Corpus, dictionary, lemmas, morphology, tafsir, translations, 6,236 verses | NLP and linguistic work | https://github.com/ceefour/quran-nlp |
| The Holy Quran Dataset (Kaggle) | CSV | 114 chapters, names, revelation place, Arabic, English, transliteration | Clean verse database | https://www.kaggle.com/datasets |
| Holy Quran Dataset (Kaggle) | XLSX | Verses in 21 languages, 32 columns | Multilingual study | https://www.kaggle.com/datasets |
| risan/quran-json | JSON | Arabic, per language translations, chapter and verse metadata | App and API use | https://github.com/risan/quran-json |
| fawazahmed0/hadith-api | JSON | Six books plus Muwatta, Arabic and English, per book numbering, grading | Exact hadith citation | https://github.com/fawazahmed0/hadith-api |
| everyayah.com | MP3 per ayah | Recitations split verse by verse, including Al-Husary | Verse level audio | https://everyayah.com |

## One column per content type

| Source | CSV | JSON | SQL | Arabic | English | Transliteration | Tafsir | Corpus / morphology | Multilingual | Metadata |
|---|---|---|---|---|---|---|---|---|---|---|
| bzekeria/quran_dataset | ✓ | ✓ |  | ✓ | ✓ |  |  |  |  | ✓ |
| hablullah/data-quran | ✓ | ✓ | ✓ | ✓ | ✓ |  |  |  | ✓ | ✓ |
| QURAN-NLP | ✓ |  |  | ✓ | ✓ |  | ✓ | ✓ |  | ✓ |
| The Holy Quran Dataset | ✓ |  |  | ✓ | ✓ | ✓ |  |  |  | ✓ |
| Holy Quran Dataset |  |  |  | ✓ | ✓ | ✓ |  |  | ✓ | ✓ |
| risan/quran-json |  | ✓ |  | ✓ | ✓ |  |  |  | ✓ | ✓ |
| fawazahmed0/hadith-api |  | ✓ |  | ✓ | ✓ |  |  |  |  | ✓ |
| everyayah.com |  |  |  | ✓ audio |  |  |  |  |  | ✓ |

## What this repository actually uses

| Need | Chosen source | Why |
|---|---|---|
| Verse text and metadata | Al Quran Cloud editions, assembled into `Quran_DB.csv` | One stable reference per ayah, four English translations, juz, hizb, topic |
| Ten languages | Al Quran Cloud, one edition per language | Same ayah numbering, so every row joins cleanly |
| Hadith search | `hadith_DB.csv` corpus | Broad coverage, English plus Arabic, grading where recorded |
| Hadith citation | fawazahmed0/hadith-api editions | One clean numbering per book, so a citation can be checked |
| Recitation | everyayah.com, Al-Husary murattal | Verse level files, freely distributed |
| English audio | edge-tts, `en-US-AndrewMultilingualNeural` | One file per ayah, generated once, stored locally |

## The joined table

`translations/Quran_translations.csv` is the join of all ten languages on surah
and ayah. Columns:

```
surah_no, ayah_no_surah, en, zh, hi, es, ar, fr, bn, pt, id, ur
```

`Quran_DB.csv` is the verse table with the full metadata:

```
id, ayah_no_quran, surah_no, surah_name_ar, surah_name_en, surah_name_roman,
ayah_no_surah, text_ar, text_en_primary, text_en_yusufali, text_en_pickthall,
text_en_arberry, juz_no, ruko_no, hizb_quarter, manzil_no, place_of_revelation,
sajdah_ayah, no_of_words, topic, subtopic
```
