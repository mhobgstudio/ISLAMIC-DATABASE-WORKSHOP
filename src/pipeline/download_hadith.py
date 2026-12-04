#!/usr/bin/env python3
"""Download the canonical hadith editions used for citations.

The bulk corpus in data/hadith/hadith_DB.csv is excellent for search but mixes
editions, so numbering repeats and cannot anchor an exact citation. For the
tree, the video overlays and bedtime.md we need one clean numbering per book.

Source: fawazahmed0/hadith-api, which republishes the six books with a stable
per-book number, the Arabic text, the English translation and the grading.

Files land in data/hadith/editions/{ara,eng}-{book}.json.

Usage: python3 src/pipeline/download_hadith.py
"""
import json
import os
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "data", "hadith", "editions")
BASE = "https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/{edition}.json"

BOOKS = ["bukhari", "muslim", "abudawud", "tirmidhi", "nasai", "ibnmajah"]
LANGS = ["ara", "eng"]


def main():
    os.makedirs(OUT, exist_ok=True)
    failures = 0
    for book in BOOKS:
        for lang in LANGS:
            edition = f"{lang}-{book}"
            dest = os.path.join(OUT, edition + ".json")
            if os.path.exists(dest) and os.path.getsize(dest) > 50000:
                print(f"  have    {edition}")
                continue
            try:
                req = urllib.request.Request(
                    BASE.format(edition=edition),
                    headers={"User-Agent": "islamic-database-hadith/1.0"})
                with urllib.request.urlopen(req, timeout=180) as resp:
                    data = resp.read()
                parsed = json.loads(data)
                count = len(parsed.get("hadiths", []))
                if count < 100:
                    raise IOError(f"only {count} hadiths")
                with open(dest + ".part", "wb") as fh:
                    fh.write(data)
                os.replace(dest + ".part", dest)
                print(f"  fetched {edition}  ({count} hadiths, {len(data)//1024//1024} MB)")
            except Exception as exc:  # noqa: BLE001
                failures += 1
                print(f"  FAILED  {edition}: {exc}", file=sys.stderr)

    present = sum(1 for b in BOOKS for l in LANGS
                  if os.path.exists(os.path.join(OUT, f"{l}-{b}.json")))
    print(f"\n{present}/{len(BOOKS)*len(LANGS)} editions in {OUT}")
    if failures:
        sys.exit(1)


if __name__ == "__main__":
    main()
