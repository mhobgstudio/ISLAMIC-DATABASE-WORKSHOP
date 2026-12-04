#!/usr/bin/env python3
"""Download the fonts needed to render every supported script as text overlay.

The overlay renderer needs real shaped text for Arabic (Qur'an), Urdu
(Nastaliq), Bengali, Devanagari and Chinese, plus a Latin serif for the
translations. Google Fonts ships all of these as OFL files, so they can be
bundled locally and used offline.

Downloads land in fonts/ next to a manifest.json that records what each file
is and under which licence it is distributed.

Usage: python3 src/pipeline/download_fonts.py
"""
import json
import os
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "assets", "fonts")
GF = "https://raw.githubusercontent.com/google/fonts/main/"

FONTS = [
    ("Amiri-Regular.ttf", "ofl/amiri/Amiri-Regular.ttf", "OFL", "Arabic serif, Qur'an body text"),
    ("Amiri-Bold.ttf", "ofl/amiri/Amiri-Bold.ttf", "OFL", "Arabic serif, emphasis"),
    ("ScheherazadeNew-Regular.ttf", "ofl/scheherazadenew/ScheherazadeNew-Regular.ttf", "OFL", "Qur'anic Naskh, wide diacritics"),
    ("NotoNaskhArabic-Regular.ttf", "ofl/notonaskharabic/NotoNaskhArabic%5Bwght%5D.ttf", "OFL", "Arabic fallback"),
    ("NotoNastaliqUrdu-Regular.ttf", "ofl/notonastaliqurdu/NotoNastaliqUrdu%5Bwght%5D.ttf", "OFL", "Urdu Nastaliq"),
    ("NotoSansBengali-Regular.ttf", "ofl/notosansbengali/NotoSansBengali%5Bwdth,wght%5D.ttf", "OFL", "Bengali"),
    ("NotoSansDevanagari-Regular.ttf", "ofl/notosansdevanagari/NotoSansDevanagari%5Bwdth,wght%5D.ttf", "OFL", "Hindi / Devanagari"),
    ("NotoSansSC-Regular.ttf", "ofl/notosanssc/NotoSansSC%5Bwght%5D.ttf", "OFL", "Chinese (Mandarin)"),
    ("CormorantGaramond-Regular.ttf", "ofl/cormorantgaramond/CormorantGaramond%5Bwght%5D.ttf", "OFL", "Cinematic Latin display"),
    ("NotoSerif-Regular.ttf", "ofl/notoserif/NotoSerif%5Bwdth,wght%5D.ttf", "OFL", "Latin translation body"),
    ("ReemKufi-Regular.ttf", "ofl/reemkufi/ReemKufi%5Bwght%5D.ttf", "OFL", "Arabic display / titles"),
]

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) islamic-database-fonts/1.0"}


def main():
    os.makedirs(OUT, exist_ok=True)
    manifest = []
    failures = 0
    for name, path, licence, note in FONTS:
        dest = os.path.join(OUT, name)
        if os.path.exists(dest) and os.path.getsize(dest) > 20000:
            manifest.append({"file": name, "licence": licence, "use": note})
            print(f"  have    {name}")
            continue
        url = GF + path
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=120) as resp:
                data = resp.read()
            if len(data) < 20000:
                raise IOError(f"short body {len(data)}")
            with open(dest + ".part", "wb") as fh:
                fh.write(data)
            os.replace(dest + ".part", dest)
            manifest.append({"file": name, "licence": licence, "use": note, "source": url})
            print(f"  fetched {name}  ({len(data)/1024:.0f} KB)")
        except Exception as exc:  # noqa: BLE001
            failures += 1
            print(f"  FAILED  {name}: {exc}", file=sys.stderr)

    with open(os.path.join(OUT, "manifest.json"), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2)
    print(f"\n{len(manifest)}/{len(FONTS)} fonts in {OUT}")
    if failures:
        sys.exit(1)


if __name__ == "__main__":
    main()
