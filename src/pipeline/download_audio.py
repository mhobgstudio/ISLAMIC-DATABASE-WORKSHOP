#!/usr/bin/env python3
"""Download the Qur'an recitation verse by verse (Al-Husary, murattal).

Source: everyayah.com, which publishes public recitations split per ayah.
Al-Husary's murattal recording is distributed there free of charge, which is
why it was chosen over the commercial encodings.

Files are named SSSAAA.mp3 (surah 3 digits + ayah 3 digits), the same scheme
everyayah uses, so any player can map a file back to its ayah without a
lookup table.

The downloader is resumable: existing non-empty files are skipped, so it can
be stopped and restarted at any time.

Usage:
    python3 src/pipeline/download_audio.py                 # full Qur'an
    python3 src/pipeline/download_audio.py --surah 1 2 3   # selected surahs
    python3 src/pipeline/download_audio.py --workers 16
"""
import argparse
import csv
import os
import sys
import threading
import time
import urllib.error
import urllib.request

BASE = "https://everyayah.com/data/Husary_128kbps/{file}.mp3"
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
QURAN_CSV = os.path.join(ROOT, "data", "Quran_DB.csv")
OUT = os.path.join(ROOT, "assets", "audio", "Al-Husary_Murattal_128kbps")

UA = "islamic-database-audio/1.0 (+local study archive)"
lock = threading.Lock()
done = 0
failed = []


def listing(surahs=None):
    """Yield (surah, ayah) for every ayah asset we need."""
    with open(QURAN_CSV, newline="", encoding="utf-8-sig") as fh:
        for row in csv.DictReader(fh):
            s = int(row["surah_no"])
            a = int(row["ayah_no_surah"])
            if surahs and s not in surahs:
                continue
            yield s, a


def fetch(surah, ayah, retries=5):
    name = f"{surah:03d}{ayah:03d}"
    path = os.path.join(OUT, name + ".mp3")
    if os.path.exists(path) and os.path.getsize(path) > 1024:
        return "skip"
    url = BASE.format(file=name)
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=45) as resp:
                data = resp.read()
            if len(data) < 1024:
                raise IOError(f"short body {len(data)}")
            tmp = path + ".part"
            with open(tmp, "wb") as fh:
                fh.write(data)
            os.replace(tmp, path)
            return "ok"
        except (urllib.error.URLError, urllib.error.HTTPError, IOError, OSError) as exc:
            if attempt == retries - 1:
                with lock:
                    failed.append((name, str(exc)))
                return "fail"
            time.sleep(1.5 * (attempt + 1))
    return "fail"


def worker(jobs, counter):
    while True:
        with lock:
            if counter[0] >= len(jobs):
                return
            idx = counter[0]
            counter[0] += 1
        result = fetch(*jobs[idx])
        global done
        with lock:
            done += 1
            if done % 200 == 0:
                print(f"  {done}/{len(jobs)} verses", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--surah", type=int, nargs="*")
    args = ap.parse_args()

    os.makedirs(OUT, exist_ok=True)
    jobs = list(listing(set(args.surah) if args.surah else None))
    print(f"Downloading {len(jobs)} verses from everyayah.com (Husary murattal)")
    print(f"Destination: {OUT}")
    started = time.time()
    counter = [0]
    threads = [threading.Thread(target=worker, args=(jobs, counter), daemon=True)
               for _ in range(args.workers)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    elapsed = time.time() - started
    present = sum(1 for s, a in jobs
                  if os.path.exists(os.path.join(OUT, f"{s:03d}{a:03d}.mp3")))
    print(f"\nDone in {elapsed/60:.1f} min. Files present: {present}/{len(jobs)}")
    if failed:
        print(f"Failed: {len(failed)}")
        for name, err in failed[:20]:
            print("  ", name, err)
        sys.exit(1)


if __name__ == "__main__":
    main()
