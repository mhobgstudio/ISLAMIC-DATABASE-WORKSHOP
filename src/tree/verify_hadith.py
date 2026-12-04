#!/usr/bin/env python3
"""Verify hadith citations by content rather than by inherited numbering.

Each row gives a label, the preferred book, and one or more phrases that must
all appear in the English text. The script prints every match with its number,
so the number written into tree_data.py is the one whose text actually says
what the entry claims.

Usage: python3 src/tree/verify_hadith.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DIR = os.path.join(ROOT, "data", "hadith", "editions")

BOOKS = ["bukhari", "muslim", "abudawud", "tirmidhi", "nasai", "ibnmajah", "muwatta"]

# label, preferred book, phrases (all must appear, case-insensitive)
QUERIES = [
    ("nothing before Him", "bukhari", ["nothing before"]),
    ("pen first created", "abudawud", ["first thing", "pen"]),
    ("pen decree", "tirmidhi", ["pen", "write"]),
    ("fifty thousand years", "muslim", ["fifty thousand years"]),
    ("throne seven hundred years", "abudawud", ["seven hundred years"]),
    ("seven earths", "bukhari", ["seven earths"]),
    ("date palm believer", "muslim", ["leaves", "do not fall"]),
    ("ant nation glorifies", "bukhari", ["ant", "glorif"]),
    ("dogs species", "abudawud", ["dogs", "species"]),
    ("house snakes jinn", "muslim", ["snakes", "jinn"]),
    ("angels light", "muslim", ["angels were created from light"]),
    ("six hundred wings", "muslim", ["six hundred wings"]),
    ("jibril revelation", "bukhari", ["jibril"]),
    ("israfil supplication", "muslim", ["israfil"]),
    ("munkar nakir", "tirmidhi", ["munkar", "nakir"]),
    ("grave questioning", "bukhari", ["grave", "question"]),
    ("angel of mountains", "bukhari", ["angel of the mountain"]),
    ("angels roads dhikr", "bukhari", ["roads and paths"]),
    ("angels gatherings", "muslim", ["gatherings", "mention"]),
    ("jinn created fire", "muslim", ["jinn were created"]),
    ("believing jinn listen", "bukhari", ["jinn", "qur'an"]),
    ("demon prayer", "bukhari", ["demon", "prayer"]),
    ("demon prayer muslim", "muslim", ["demon", "prayer"]),
    ("qarin companion", "muslim", ["qarin"]),
    ("bones provision jinn", "muslim", ["bones", "jinn"]),
    ("bones dung jinn", "tirmidhi", ["dung", "bones"]),
    ("adam sixty cubits", "bukhari", ["sixty cubits"]),
    ("adam handful earth", "abudawud", ["handful", "earth"]),
    ("woman rib", "bukhari", ["rib"]),
    ("sons of nuh", "tirmidhi", ["sam", "ham", "yafith"]),
    ("nine hundred ninety nine", "bukhari", ["nine hundred and ninety"]),
    ("bayt mamur", "bukhari", ["mamur"]),
    ("sidrat muntaha", "muslim", ["sidrat"]),
    ("people of paradise", "bukhari", ["people of paradise"]),
    ("fire seventy parts", "bukhari", ["seventy parts"]),
    ("fire muslim", "muslim", ["seventy"]),
    ("beast of earth", "muslim", ["beast"]),
    ("kinana quraysh", "muslim", ["kinana"]),
    ("yaqub ishaq", "bukhari", ["ishaq"]),
]


def main():
    books = {}
    for book in BOOKS:
        path = os.path.join(DIR, f"eng-{book}.json")
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                books[book] = json.load(fh)["hadiths"]

    for label, preferred, phrases in QUERIES:
        print(f"\n### {label}   (prefer {preferred})")
        order = [preferred] + [b for b in books if b != preferred]
        shown = 0
        for book in order:
            for h in books.get(book, []):
                text = (h.get("text") or "").lower()
                if all(p.lower() in text for p in phrases):
                    grades = ", ".join(g.get("grade", "") for g in (h.get("grades") or []))
                    print(f"  {book} {h.get('hadithnumber')} [{grades or 'no grade'}] "
                          f"{(h.get('text') or '')[:130].replace(chr(10), ' ')}")
                    shown += 1
                    break
            if shown >= 2:
                break
        if not shown:
            print("  NO MATCH")


if __name__ == "__main__":
    main()
