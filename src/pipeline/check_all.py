#!/usr/bin/env python3
"""Check that every deliverable is present and complete.

Returns exit code 0 only when the corpus, translations, audio, TTS, indices,
videos, tree and book all meet their expected counts. Safe to run while the
background jobs are still working: it reports partial counts without crashing.

Usage: python3 src/pipeline/check_all.py
"""
import csv
import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def count(pattern):
    return len(glob.glob(os.path.join(ROOT, pattern)))


def main():
    rows = []

    def add(name, got, want, extra=""):
        ok = got >= want
        rows.append((ok, name, got, want, extra))
        return ok

    verses = 0
    with open(os.path.join(ROOT, "data", "Quran_DB.csv"), newline="", encoding="utf-8-sig") as fh:
        verses = sum(1 for _ in csv.DictReader(fh))
    add("Quran_DB.csv verses", verses, 6236)

    add("recitation files", count("assets/audio/Al-Husary_Murattal_128kbps/*.mp3"), 6236)
    add("English TTS files", count("assets/audio/tts_en/saheeh/*.mp3"), 6236)

    langs = []
    manifest = os.path.join(ROOT, "data", "translations", "manifest.json")
    if os.path.exists(manifest):
        with open(manifest, encoding="utf-8") as fh:
            langs = json.load(fh).get("languages", [])
    add("translation languages", len(langs), 10)

    add("fonts", count("assets/fonts/*.ttf"), 11)
    add("visuals", count("assets/visuals/*.jpg"), 3)

    hadith_indexed = 0
    meta = os.path.join(ROOT, "indexes", "rag", "hadith_meta.jsonl")
    if os.path.exists(meta):
        with open(meta, encoding="utf-8") as fh:
            hadith_indexed = sum(1 for line in fh if line.strip())
    add("hadith indexed", hadith_indexed, 80000)
    add("quran index", os.path.getsize(os.path.join(ROOT, "indexes", "rag", "quran.matrix.joblib"))
        if os.path.exists(os.path.join(ROOT, "indexes", "rag", "quran.matrix.joblib")) else 0,
        1000, "bytes")

    add("surah videos", count("assets/video/*.mp4"), 114)

    tree = os.path.join(ROOT, "src", "tree", "index.html")
    tree_ok = os.path.exists(tree) and os.path.getsize(tree) > 100000
    rows.append((tree_ok, "src/tree/index.html", os.path.getsize(tree) if os.path.exists(tree) else 0,
                 100000, "bytes"))

    book = os.path.join(ROOT, "data", "bedtime.md")
    book_bytes = os.path.getsize(book) if os.path.exists(book) else 0
    rows.append((book_bytes > 20000, "bedtime.md", book_bytes, 20000, "bytes"))

    width = max(len(r[1]) for r in rows)
    failures = 0
    for ok, name, got, want, extra in rows:
        mark = "ok  " if ok else "MISS"
        if not ok:
            failures += 1
        print(f"[{mark}] {name:<{width}} {got}/{want} {extra}")
    print()
    print("all complete" if not failures else f"{failures} item(s) still outstanding")
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
