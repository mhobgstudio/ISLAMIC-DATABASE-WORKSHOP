#!/usr/bin/env python3
"""Render each surah as soon as its English audio is complete.

The TTS pass runs in six parallel workers. Rather than wait for all 6,236
verses before starting the video work, this loop checks every minute which
surahs now have every verse audio file, renders those, and exits once all 114
surahs are on disk.

Usage: python3 src/pipeline/orchestrate.py
"""
import csv
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
QURAN = os.path.join(ROOT, "data", "Quran_DB.csv")
TTS = os.path.join(ROOT, "assets", "audio", "tts_en", "saheeh")
VIDEO = os.path.join(ROOT, "assets", "video")
PY = os.path.join(ROOT, ".venv-media", "bin", "python")


def surah_map():
    out = {}
    with open(QURAN, newline="", encoding="utf-8-sig") as fh:
        for row in csv.DictReader(fh):
            out.setdefault(int(row["surah_no"]), []).append(int(row["ayah_no_surah"]))
    return out


def rendered(surah):
    for name in os.listdir(VIDEO) if os.path.isdir(VIDEO) else []:
        if name.startswith(f"{surah:03d}-") and name.endswith(".mp4"):
            if os.path.getsize(os.path.join(VIDEO, name)) > 200000:
                return True
    return False


def complete(surah, ayahs):
    return all(os.path.exists(os.path.join(TTS, f"{surah:03d}{a:03d}.mp3"))
               for a in ayahs)


def main():
    os.makedirs(VIDEO, exist_ok=True)
    smap = surah_map()
    pending = set(smap)
    idle = 0
    while pending:
        ready = sorted(s for s in pending if complete(s, smap[s]))
        if ready:
            print(f"[{time.strftime('%H:%M:%S')}] rendering {len(ready)} surahs: "
                  f"{' '.join(map(str, ready))}", flush=True)
            r = subprocess.run([PY, os.path.join(ROOT, "src", "pipeline", "render_videos.py"),
                                "--surah", *map(str, ready), "--workers", "8"],
                               cwd=ROOT)
            for s in ready:
                if rendered(s):
                    pending.discard(s)
            print(f"  remaining surahs: {len(pending)}", flush=True)
            idle = 0
        else:
            idle += 1
            have = sum(len([f for f in os.listdir(TTS) if f.startswith(f"{s:03d}")])
                       for s in pending)
            print(f"[{time.strftime('%H:%M:%S')}] waiting, {len(pending)} surahs pending, "
                  f"{have} verse audio files present", flush=True)
            if idle > 90:
                print("no progress for 90 minutes, stopping", flush=True)
                break
            time.sleep(45)

    print(f"done: {len(smap) - len(pending)}/{len(smap)} surah videos present", flush=True)
    return 0 if not pending else 1


if __name__ == "__main__":
    sys.exit(main())
