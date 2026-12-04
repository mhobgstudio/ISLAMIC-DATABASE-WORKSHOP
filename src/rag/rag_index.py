#!/usr/bin/env python3
"""Build the retrieval indices for the Qur'an and the hadith corpus.

Two indices, both TF-IDF with sublinear term frequency:

  quran   6,236 verses, English translation plus the surah and topic metadata
  hadith  120k+ reports from the major collections, English text with grading

TF-IDF was chosen over a neural embedding model on purpose. It is fully
offline, deterministic, has no model download, and for scripture retrieval the
exact wording matters more than paraphrase. The retriever also adds a small
topic boost so that a query about patience favours verses tagged with that
topic rather than only verses that happen to contain the word.

Outputs land in indexes/rag/ as joblib matrices plus jsonl metadata.

Usage: python3 src/rag/rag_index.py [--skip-hadith]
"""
import argparse
import csv
import json
import os
import sys
import time

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer

import rag_config as cfg


def write_jsonl(path, rows):
    with open(path, "w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def build_quran():
    print("Qur'an: reading", cfg.QURAN_CSV)
    texts, meta = [], []
    with open(cfg.QURAN_CSV, newline="", encoding="utf-8-sig") as fh:
        for row in csv.DictReader(fh):
            en = (row.get("text_en_primary") or row.get("text_en_yusufali") or
                  row.get("text_en_pickthall") or "").strip()
            ar = (row.get("text_ar") or "").strip()
            topic = (row.get("topic") or "").strip()
            subtopic = (row.get("subtopic") or "").strip()
            surah = row.get("surah_name_en", "")
            surah_roman = row.get("surah_name_roman", "")
            doc = " ".join(x for x in [
                en, surah, surah_roman, topic, subtopic,
                "surah", f"surah {row['surah_no']}", f"ayah {row['ayah_no_surah']}",
            ] if x)
            texts.append(doc)
            meta.append({
                "id": f"q{row['surah_no']}:{row['ayah_no_surah']}",
                "type": "quran",
                "surah_no": int(row["surah_no"]),
                "ayah_no_surah": int(row["ayah_no_surah"]),
                "ayah_no_quran": int(row["ayah_no_quran"]),
                "surah_name_en": surah,
                "surah_name_roman": surah_roman,
                "surah_name_ar": row.get("surah_name_ar", ""),
                "text_ar": ar,
                "text_en": en,
                "topic": topic,
                "subtopic": subtopic,
                "juz_no": row.get("juz_no", ""),
                "place_of_revelation": row.get("place_of_revelation", ""),
                "reference": f"{row['surah_no']}:{row['ayah_no_surah']}",
                "source_display": f"Qur'an {surah} {row['surah_no']}:{row['ayah_no_surah']}",
            })

    vectorizer = TfidfVectorizer(
        stop_words="english", sublinear_tf=True, ngram_range=(1, 2),
        min_df=1, max_features=120000, strip_accents="unicode")
    matrix = vectorizer.fit_transform(texts)
    joblib.dump(vectorizer, cfg.QURAN_VEC)
    joblib.dump(matrix, cfg.QURAN_MAT)
    write_jsonl(cfg.QURAN_META, meta)
    print(f"  {matrix.shape[0]} verses, {matrix.shape[1]} features")
    return matrix.shape[0]


def build_hadith(limit=0):
    print("Hadith: reading", cfg.HADITH_CSV, "(large file)")
    texts, meta = [], []
    started = time.time()
    skipped = 0
    with open(cfg.HADITH_CSV, newline="", encoding="utf-8-sig", errors="replace") as fh:
        for i, row in enumerate(csv.DictReader(fh)):
            if limit and len(texts) >= limit:
                break
            en = (row.get("text_en") or "").strip()
            if len(en) < 40:
                skipped += 1
                continue
            collection = (row.get("collection") or "").strip()
            grade = (row.get("grade") or "").strip()
            topic = (row.get("topic") or "").strip()
            chapter = (row.get("chapter_name_en") or "").strip()
            book = (row.get("book_name_en") or "").strip()
            narrator = (row.get("narrator") or "").strip()
            texts.append(en)
            meta.append({
                "id": f"h{row.get('id', i)}",
                "type": "hadith",
                "collection": collection,
                "collection_ar": row.get("collection_ar", ""),
                "hadith_no": str(row.get("hadith_no") or ""),
                "book_name": book,
                "chapter_name": chapter,
                "text_ar": (row.get("matn_only_ar") or row.get("text_ar") or "")[:4000],
                "text_en": en[:6000],
                "narrator": narrator,
                "grade": grade,
                "strength": (row.get("strength") or "").strip(),
                "topic": topic,
                "source": (row.get("source") or "").strip(),
                "reference": f"{collection} {row.get('hadith_no') or ''}".strip(),
                "source_display": f"{collection} #{row.get('hadith_no') or ''}".strip(),
            })
            if len(texts) % 20000 == 0:
                print(f"  read {len(texts)} usable reports "
                      f"({time.time()-started:.0f}s)", flush=True)

    print(f"  usable reports: {len(texts)} (skipped {skipped} without English)")
    if not texts:
        raise SystemExit("no hadith text found")

    vectorizer = TfidfVectorizer(
        stop_words="english", sublinear_tf=True, ngram_range=(1, 1),
        min_df=2, max_features=200000, strip_accents="unicode", dtype="float32")
    matrix = vectorizer.fit_transform(texts)
    joblib.dump(vectorizer, cfg.HADITH_VEC)
    joblib.dump(matrix, cfg.HADITH_MAT)
    write_jsonl(cfg.HADITH_META, meta)
    print(f"  matrix {matrix.shape}, built in {time.time()-started:.0f}s")
    return matrix.shape[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-hadith", action="store_true")
    ap.add_argument("--limit", type=int, default=cfg.MAX_HADITH_ROWS)
    args = ap.parse_args()
    cfg.ensure_dirs()
    nq = build_quran()
    nh = 0 if args.skip_hadith else build_hadith(args.limit)
    print(json.dumps({"quran": nq, "hadith": nh}, indent=2))


if __name__ == "__main__":
    main()
