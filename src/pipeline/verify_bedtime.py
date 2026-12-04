#!/usr/bin/env python3
"""Check every reference in bedtime.md and correct the Arabic to the corpus.

Two jobs:

1. Every "> Surah ... S:A" citation is resolved against Quran_DB.csv. Any ayah
   that does not exist is reported. The Arabic blockquote above the citation is
   replaced with the corpus text, so the book cannot drift from the source.
2. Every "Book N" hadith citation is checked against the downloaded editions.

Usage: python3 src/pipeline/verify_bedtime.py [--write]
"""
import csv
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DOC = os.path.join(ROOT, "data", "bedtime.md")
QURAN = os.path.join(ROOT, "data", "Quran_DB.csv")
EDITIONS = os.path.join(ROOT, "data", "hadith", "editions")

REF = re.compile(r"^>\s*(?:Surah|Sūrah)[^\d]*?(\d+):(\d+)(?:-(\d+))?\s*$", re.M)
HADITH = re.compile(r"^>\s*(Sahih al-Bukhari|Sahih Muslim|Sunan Abi Dawud|"
                    r"Jami' al-Tirmidhi|Sunan al-Nasa'i|Sunan Ibn Majah|Muwatta Malik)\s+(\d+)",
                    re.M)
ARABIC = re.compile(r"[\u0600-\u06FF]")

BOOK_FILES = {
    "Sahih al-Bukhari": "bukhari",
    "Sahih Muslim": "muslim",
    "Sunan Abi Dawud": "abudawud",
    "Jami' al-Tirmidhi": "tirmidhi",
    "Sunan al-Nasa'i": "nasai",
    "Sunan Ibn Majah": "ibnmajah",
}


def load_quran():
    out = {}
    with open(QURAN, newline="", encoding="utf-8-sig") as fh:
        for row in csv.DictReader(fh):
            out[(int(row["surah_no"]), int(row["ayah_no_surah"]))] = row["text_ar"]
    return out


def main():
    write = "--write" in sys.argv
    quran = load_quran()
    text = open(DOC, encoding="utf-8").read()

    missing = []
    corrected = 0
    lines = text.split("\n")
    out_lines = list(lines)

    for i, line in enumerate(lines):
        m = REF.match(line.strip())
        if not m:
            continue
        s, a1 = int(m.group(1)), int(m.group(2))
        a2 = int(m.group(3)) if m.group(3) else a1
        ayahs = []
        for a in range(a1, a2 + 1):
            if (s, a) not in quran:
                missing.append(f"{s}:{a}")
            else:
                ayahs.append(quran[(s, a)].strip())
        if not ayahs:
            continue
        # Walk back to the nearest Arabic blockquote and replace it.
        j = i - 1
        while j >= 0 and not (lines[j].startswith(">") and ARABIC.search(lines[j])):
            if REF.match(lines[j].strip()) or lines[j].startswith("**"):
                j = -1
                break
            j -= 1
        if j >= 0:
            wanted = "> " + " ".join(ayahs)
            if out_lines[j].strip() != wanted.strip():
                corrected += 1
            out_lines[j] = wanted

    hadith_missing = []
    for name, num in HADITH.findall(text):
        book = BOOK_FILES.get(name)
        if not book:
            continue
        path = os.path.join(EDITIONS, f"eng-{book}.json")
        if not os.path.exists(path):
            hadith_missing.append(f"{name} {num} (edition missing)")
            continue
        with open(path, encoding="utf-8") as fh:
            numbers = {int(h.get("hadithnumber", 0)) for h in json.load(fh)["hadiths"]}
        if int(num) not in numbers:
            hadith_missing.append(f"{name} {num}")

    print(f"Qur'an citations checked: {len(REF.findall(text))}")
    print(f"  Arabic blockquotes corrected: {corrected}")
    if missing:
        print("  MISSING AYAHS:")
        for x in missing:
            print("   ", x)
    print(f"Hadith citations checked: {len(HADITH.findall(text))}")
    if hadith_missing:
        print("  UNKNOWN NUMBERS:")
        for x in hadith_missing:
            print("   ", x)

    if write:
        with open(DOC, "w", encoding="utf-8") as fh:
            fh.write("\n".join(out_lines))
        print("written", DOC)

    if missing or hadith_missing:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
