#!/usr/bin/env python3
"""Render one video per surah from the local audio, visuals and text.

Each ayah is one segment: the Arabic recitation, a short pause, the English
reading, then a pause. The picture is a still from visuals/ with the Arabic
verse and its English translation drawn over it. Long verses are paginated
rather than shrunk into unreadability, and each page holds the screen for an
equal share of the ayah's audio.

Everything is local. No network is used at render time.

Output
    video/001-Al-Fatihah.mp4

Usage
    python3 src/pipeline/render_videos.py                 # every surah
    python3 src/pipeline/render_videos.py --surah 1 112
    python3 src/pipeline/render_videos.py --surah 1 --workers 2
"""
import argparse
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
QURAN_CSV = os.path.join(ROOT, "data", "Quran_DB.csv")
AUDIO_AR = os.path.join(ROOT, "assets", "audio", "Al-Husary_Murattal_128kbps")
AUDIO_EN = os.path.join(ROOT, "assets", "audio", "tts_en", "saheeh")
VISUALS = os.path.join(ROOT, "assets", "visuals")
OUT = os.path.join(ROOT, "assets", "video")
WORK = os.path.join(OUT, "_segments")
FONTS = os.path.join(ROOT, "assets", "fonts")

W, H, FPS = 1280, 720, 12
AR_GAP, EN_GAP = 0.35, 0.65
CRF = "28"

FONT_AR = os.path.join(FONTS, "Amiri-Regular.ttf")
FONT_EN = os.path.join(FONTS, "NotoSerif-Regular.ttf")
FONT_UI = os.path.join(FONTS, "CormorantGaramond-Regular.ttf")

BACKGROUNDS = ["night-desert.jpg", "mountains-dawn.jpg", "moonlit-sea.jpg"]


def run(cmd, **kw):
    return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          check=False, **kw)


def duration_of(path):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "csv=p=0", path])
    try:
        return float(r.stdout.decode().strip())
    except ValueError:
        return 0.0


def load_verses(surahs=None):
    rows = []
    with open(QURAN_CSV, newline="", encoding="utf-8-sig") as fh:
        for row in csv.DictReader(fh):
            s = int(row["surah_no"])
            if surahs and s not in surahs:
                continue
            rows.append({
                "surah": s,
                "ayah": int(row["ayah_no_surah"]),
                "ar": (row["text_ar"] or "").strip(),
                "en": (row["text_en_primary"] or row["text_en_yusufali"] or "").strip(),
                "surah_roman": row["surah_name_roman"],
                "surah_ar": row["surah_name_ar"],
                "surah_en": row["surah_name_en"],
            })
    return rows


# ---------------------------------------------------------------- text layout
def clean_text(text):
    for bad in ("\u2014", "\u2013", "\u2015"):
        text = text.replace(bad, ", ")
    return " ".join(text.split())


def wrap_by_width(draw, text, font, max_w, rtl=False):
    kw = {"direction": "rtl", "language": "ar"} if rtl else {}
    words = text.split()
    lines, line = [], ""
    for w in words:
        trial = (line + " " + w).strip()
        if draw.textlength(trial, font=font, **kw) <= max_w or not line:
            line = trial
        else:
            lines.append(line)
            line = w
    if line:
        lines.append(line)
    return lines


def paginate(draw, text, font_path, max_w, max_lines, start_size, min_size,
             is_arabic=False):
    """Return a list of pages, each a list of display lines.

    Arabic is shaped by Raqm/HarfBuzz at draw time, so the logical text is
    measured and passed through untouched.
    """
    text = clean_text(text)
    size = start_size
    while size > min_size:
        font = ImageFont.truetype(font_path, size)
        lines = wrap_by_width(draw, text, font, max_w, rtl=is_arabic)
        if len(lines) <= max_lines * 3:
            break
        size -= 4
    font = ImageFont.truetype(font_path, max(size, min_size))
    lines = wrap_by_width(draw, text, font, max_w, rtl=is_arabic)
    pages = [lines[i:i + max_lines] for i in range(0, len(lines), max_lines)]
    return pages, max(size, min_size)


def background(surah):
    name = BACKGROUNDS[(surah - 1) % len(BACKGROUNDS)]
    path = os.path.join(VISUALS, name)
    if not os.path.exists(path):
        path = os.path.join(VISUALS, BACKGROUNDS[0])
    img = Image.open(path).convert("RGB").resize((W, H), Image.LANCZOS)
    img = img.filter(ImageFilter.GaussianBlur(2.2))
    shade = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(shade)
    for y in range(H):
        # darker at the top and the bottom, clearer in the middle
        t = y / H
        v = int(150 + 70 * abs(0.5 - t) * 2)
        d.line([(0, y), (W, y)], fill=min(235, v))
    img = Image.composite(Image.new("RGB", (W, H), (4, 7, 12)), img, shade)
    return img


def render_card(base, surah, ayah, surah_roman, surah_ar, ar_lines, ar_size,
                en_lines, en_size, page, pages, is_intro=False):
    img = base.copy()
    d = ImageDraw.Draw(img)

    f_ui = ImageFont.truetype(FONT_UI, 26)
    f_small = ImageFont.truetype(FONT_UI, 18)
    f_ar = ImageFont.truetype(FONT_AR, ar_size)
    f_en = ImageFont.truetype(FONT_EN, en_size)

    gold = (201, 162, 83)
    ivory = (236, 228, 211)
    soft = (176, 170, 155)

    # top rule
    d.line([(70, 58), (W - 70, 58)], fill=(201, 162, 83, 90), width=1)
    if surah_ar:
        d.text((W - 70, 76), surah_ar, font=ImageFont.truetype(FONT_AR, 30),
               fill=gold, anchor="ra", direction="rtl", language="ar")
    d.text((70, 76), f"{surah_roman}", font=f_ui, fill=ivory)
    if not is_intro:
        d.text((70, 108), f"Ayah {ayah}", font=f_small, fill=soft)

    # Arabic block, vertically centred a little above the middle
    line_h = int(ar_size * 1.72)
    block_h = line_h * len(ar_lines)
    y = (H - block_h) // 2 - 40
    for line in ar_lines:
        d.text((W - 70, y), line, font=f_ar, fill=(246, 238, 222), anchor="ra",
               direction="rtl", language="ar")
        y += line_h

    # rule between the two languages
    ry = y + 14
    d.line([(W * 0.30, ry), (W * 0.70, ry)], fill=(201, 162, 83, 70), width=1)

    # English block below
    ey = ry + 22
    en_h = int(en_size * 1.6)
    for line in en_lines:
        d.text((W / 2, ey), line, font=f_en, fill=soft, anchor="ma")
        ey += en_h

    # footer
    foot = f"Qur'an {surah}:{ayah} · Saheeh International"
    if pages > 1:
        foot += f" · {page}/{pages}"
    d.text((W / 2, H - 44), foot, font=f_small, fill=(120, 116, 104), anchor="ma")
    d.line([(70, H - 76), (W - 70, H - 76)], fill=(201, 162, 83, 60), width=1)
    return img


def build_audio(surah, ayah, dest):
    ar = os.path.join(AUDIO_AR, f"{surah:03d}{ayah:03d}.mp3")
    en = os.path.join(AUDIO_EN, f"{surah:03d}{ayah:03d}.mp3")
    if not (os.path.exists(ar) and os.path.exists(en)):
        return None
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", ar,
        "-f", "lavfi", "-t", str(AR_GAP), "-i", "anullsrc=r=44100:cl=mono",
        "-i", en,
        "-f", "lavfi", "-t", str(EN_GAP), "-i", "anullsrc=r=44100:cl=mono",
        "-filter_complex",
        "[0:a]aresample=44100,aformat=channel_layouts=mono[a0];"
        "[2:a]aresample=44100,aformat=channel_layouts=mono[a2];"
        "[a0][1:a][a2][3:a]concat=n=4:v=0:a=1[out]",
        "-map", "[out]", "-c:a", "aac", "-b:a", "96k", dest,
    ]
    r = run(cmd)
    return dest if r.returncode == 0 else None


def build_segment(job):
    """Render one ayah: a silent image sequence muxed with its audio."""
    (surah, ayah, ar_text, en_text, roman, surah_ar) = job
    seg_dir = os.path.join(WORK, f"{surah:03d}")
    os.makedirs(seg_dir, exist_ok=True)
    seg = os.path.join(seg_dir, f"{ayah:03d}.mp4")
    if os.path.exists(seg) and os.path.getsize(seg) > 20000:
        return seg

    tmp = tempfile.mkdtemp(prefix=f"v{surah:03d}{ayah:03d}_", dir=WORK)
    try:
        audio = build_audio(surah, ayah, os.path.join(tmp, "a.m4a"))
        if not audio:
            return None
        total = duration_of(audio)
        if total <= 0.2:
            return None

        base = background(surah)
        probe = ImageDraw.Draw(base)
        ar_pages, ar_size = paginate(probe, ar_text, FONT_AR, W - 200, 6, 46, 20,
                                     is_arabic=True)
        en_pages, en_size = paginate(probe, en_text, FONT_EN, W - 260, 5, 26, 14)
        pages = max(len(ar_pages), len(en_pages))
        share = total / pages
        cards = []
        for i in range(pages):
            ar_lines = ar_pages[i] if i < len(ar_pages) else []
            en_lines = en_pages[i] if i < len(en_pages) else []
            img = render_card(base, surah, ayah, roman, surah_ar, ar_lines, ar_size,
                              en_lines, en_size, i + 1, pages)
            path = os.path.join(tmp, f"c{i:02d}.jpg")
            img.save(path, quality=90)
            cards.append(path)

        listing = os.path.join(tmp, "cards.txt")
        with open(listing, "w", encoding="utf-8") as fh:
            for c in cards:
                fh.write(f"file '{c}'\nduration {share:.3f}\n")
            fh.write(f"file '{cards[-1]}'\n")

        cmd = [
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "concat", "-safe", "0", "-i", listing,
            "-i", audio,
            "-c:v", "libx264", "-preset", "ultrafast", "-tune", "stillimage",
            "-crf", CRF, "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-c:a", "copy", "-shortest", "-movflags", "+faststart",
            seg,
        ]
        r = run(cmd)
        if r.returncode != 0:
            return None
        return seg
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def intro_card(surah, roman, surah_ar, surah_en, count, dest_base):
    base = background(surah)
    d = ImageDraw.Draw(base)
    f_ar = ImageFont.truetype(FONT_AR, 62)
    f_t = ImageFont.truetype(FONT_UI, 40)
    f_s = ImageFont.truetype(FONT_UI, 20)
    d.text((W / 2, H / 2 - 90), surah_ar, font=f_ar, fill=(201, 162, 83),
           anchor="ma", direction="rtl", language="ar")
    d.text((W / 2, H / 2 - 10), roman, font=f_t, fill=(236, 228, 211), anchor="ma")
    d.text((W / 2, H / 2 + 46), f"{surah_en} · {count} ayat", font=f_s,
           fill=(150, 145, 130), anchor="ma")
    d.line([(W / 2 - 120, H / 2 + 20), (W / 2 - 30, H / 2 + 20)], fill=(201, 162, 83), width=1)
    d.line([(W / 2 + 30, H / 2 + 20), (W / 2 + 120, H / 2 + 20)], fill=(201, 162, 83), width=1)
    path = dest_base + "_intro.jpg"
    base.save(path, quality=90)
    return path


def render_surah(surah, verses):
    seg_dir = os.path.join(WORK, f"{surah:03d}")
    os.makedirs(seg_dir, exist_ok=True)
    roman = verses[0]["surah_roman"].replace(" ", "-").replace("'", "")
    roman = "".join(c for c in roman if c.isalnum() or c == "-")
    out = os.path.join(OUT, f"{surah:03d}-{roman}.mp4")
    if os.path.exists(out) and os.path.getsize(out) > 200000:
        return out, "cached"

    segments = [os.path.join(seg_dir, f"{v['ayah']:03d}.mp4") for v in verses]
    segments = [s for s in segments if os.path.exists(s)]
    if not segments:
        return None, "no segments"

    intro = intro_card(surah, verses[0]["surah_roman"], verses[0]["surah_ar"],
                       verses[0]["surah_en"], len(verses), os.path.join(seg_dir, "intro"))
    tmp = tempfile.mkdtemp(prefix=f"concat{surah:03d}_", dir=WORK)
    try:
        intro_clip = os.path.join(tmp, "000.mp4")
        r = run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", intro,
                 "-f", "lavfi", "-t", "2.4", "-i", "anullsrc=r=44100:cl=mono",
                 "-c:v", "libx264", "-preset", "ultrafast", "-tune", "stillimage",
                 "-crf", CRF, "-pix_fmt", "yuv420p", "-r", str(FPS),
                 "-c:a", "aac", "-b:a", "64k", "-shortest", intro_clip])
        if r.returncode == 0:
            segments = [intro_clip] + segments
        listing = os.path.join(tmp, "all.txt")
        with open(listing, "w", encoding="utf-8") as fh:
            for s in segments:
                fh.write(f"file '{s}'\n")
        r = run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
                 "-i", listing, "-c", "copy", "-movflags", "+faststart", out])
        if r.returncode != 0:
            return None, r.stderr.decode()[:200]
        return out, "rendered"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--surah", type=int, nargs="*")
    ap.add_argument("--workers", type=int, default=max(2, (os.cpu_count() or 4) // 2))
    args = ap.parse_args()

    os.makedirs(OUT, exist_ok=True)
    os.makedirs(WORK, exist_ok=True)
    verses = load_verses(set(args.surah) if args.surah else None)
    if not verses:
        print("no verses")
        return

    by_surah = {}
    for v in verses:
        by_surah.setdefault(v["surah"], []).append(v)

    missing = [v for v in verses
               if not os.path.exists(os.path.join(AUDIO_EN, f"{v['surah']:03d}{v['ayah']:03d}.mp3"))]
    print(f"{len(verses)} ayat across {len(by_surah)} surahs, {len(missing)} without English audio")
    if missing:
        print("  the render will stop at the first gap; finish the TTS pass first")

    jobs = [(v["surah"], v["ayah"], v["ar"], v["en"], v["surah_roman"], v["surah_ar"])
            for v in verses
            if v not in missing]
    started = time.time()
    done = failed = 0
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(build_segment, j): j for j in jobs}
        for fut in as_completed(futures):
            try:
                res = fut.result()
            except Exception:  # noqa: BLE001
                res = None
            if res:
                done += 1
            else:
                failed += 1
            if (done + failed) % 100 == 0:
                rate = (done + failed) / max(1e-6, time.time() - started)
                left = (len(jobs) - done - failed) / max(rate, 1e-6)
                print(f"  segments {done+failed}/{len(jobs)} "
                      f"({rate*60:.0f}/min, ~{left/60:.0f} min left)", flush=True)

    print(f"segments ready: {done}, failed: {failed} in {(time.time()-started)/60:.1f} min")
    for surah in sorted(by_surah):
        if args.surah and surah not in args.surah:
            continue
        out, status = render_surah(surah, by_surah[surah])
        print(f"  {surah:3d} {status:9s} {os.path.basename(out) if out else ''}", flush=True)


if __name__ == "__main__":
    main()
