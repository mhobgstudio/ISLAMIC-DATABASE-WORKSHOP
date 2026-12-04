#!/usr/bin/env python3
"""Generate one English audio file per ayah with edge-tts.

Voice: en-US-AndrewMultilingualNeural (male, multilingual).

Output: audio/tts_en/saheeh/SSSAAA.mp3, one file per ayah, matching the naming
used by the Arabic recitation so a player can pair them by filename alone.

The whole Qur'an is 6,236 files, so the job is resumable: any file that already
exists and is non-trivial in size is skipped on the next run. Generation needs
the network once; playback afterwards is fully offline.

Usage:
    python3 src/pipeline/tts_verses.py                  # whole Qur'an
    python3 src/pipeline/tts_verses.py --surah 1 114    # selected surahs
    python3 src/pipeline/tts_verses.py --concurrency 6
"""
import argparse
import asyncio
import csv
import os
import random
import sys

import edge_tts

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
QURAN_CSV = os.path.join(ROOT, "data", "Quran_DB.csv")
OUT = os.path.join(ROOT, "assets", "audio", "tts_en", "saheeh")
VOICE = "en-US-AndrewMultilingualNeural"

DONE = 0
FAILED = []
LOCK = asyncio.Lock()


def clean_for_tts(text):
    """Remove characters the speech service refuses to read.

    The translation uses ornamental brackets for interpolations and em dashes
    for asides. Both are invisible in speech but can make the service return
    no audio at all, so they are replaced with plain punctuation.
    """
    for bad in ("\u02f9", "\u02fa", "\u2014", "\u2013", "\u2015"):
        text = text.replace(bad, " " if bad in ("\u02f9", "\u02fa") else ", ")
    return " ".join(text.split()).strip()


def verses(surahs=None):
    rows = []
    with open(QURAN_CSV, newline="", encoding="utf-8-sig") as fh:
        for row in csv.DictReader(fh):
            s = int(row["surah_no"])
            if surahs and s not in surahs:
                continue
            text = clean_for_tts(row.get("text_en_primary") or "")
            if not text:
                continue
            rows.append((s, int(row["ayah_no_surah"]), text))
    return rows


async def synth(surah, ayah, text, sem, retries=5):
    name = f"{surah:03d}{ayah:03d}"
    path = os.path.join(OUT, name + ".mp3")
    if os.path.exists(path) and os.path.getsize(path) > 2000:
        return
    async with sem:
        for attempt in range(retries):
            try:
                communicate = edge_tts.Communicate(text, VOICE)
                tmp = path + ".part"
                await communicate.save(tmp)
                if os.path.getsize(tmp) < 2000:
                    raise IOError("suspiciously small audio")
                os.replace(tmp, path)
                break
            except Exception as exc:  # noqa: BLE001 - network flake, retry
                if attempt == retries - 1:
                    async with LOCK:
                        FAILED.append((name, str(exc)))
                    break
                await asyncio.sleep(1.5 * (attempt + 1) + random.random())
    global DONE
    async with LOCK:
        DONE += 1
        if DONE % 100 == 0:
            print(f"  {DONE} verses synthesised", flush=True)


async def run(jobs, concurrency):
    sem = asyncio.Semaphore(concurrency)
    await asyncio.gather(*(synth(s, a, t, sem) for s, a, t in jobs))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--concurrency", type=int, default=6)
    ap.add_argument("--surah", type=int, nargs="*")
    args = ap.parse_args()

    os.makedirs(OUT, exist_ok=True)
    jobs = verses(set(args.surah) if args.surah else None)
    print(f"Synthesising {len(jobs)} verses with {VOICE}")
    print(f"Destination: {OUT}")
    asyncio.run(run(jobs, args.concurrency))

    present = sum(1 for s, a, _ in jobs
                  if os.path.exists(os.path.join(OUT, f"{s:03d}{a:03d}.mp3")))
    print(f"\nFiles present: {present}/{len(jobs)}")
    if FAILED:
        print(f"Failed: {len(FAILED)}")
        for name, err in FAILED[:20]:
            print("  ", name, err)
        sys.exit(1)


if __name__ == "__main__":
    main()
