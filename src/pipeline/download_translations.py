#!/usr/bin/env python3
"""Download the Qur'an in the ten most widely spoken languages.

Languages are taken from the ordering the project was asked to support:
English, Mandarin Chinese, Hindi, Spanish, Arabic, French, Bengali,
Portuguese, Indonesian, Urdu.

Each language is fetched whole from the Al Quran Cloud API (one request per
edition), cached in data/translations/editions/<identifier>.json, then written out
three ways:

  data/translations/<lang>_<identifier>.csv   one row per ayah
  data/translations/Quran_translations.csv    all languages joined per ayah
  data/translations/manifest.json             what was downloaded, edition names

Usage: python3 src/pipeline/download_translations.py
"""
import csv
import json
import os
import sys
import urllib.request

API = "https://api.alquran.cloud/v1/quran/{edition}"
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "data", "translations")
CACHE = os.path.join(OUT, "editions")

# language code -> (column name, edition identifier, human readable edition)
EDITIONS = [
    ("en", "English", "en.sahih", "Saheeh International"),
    ("zh", "Chinese", "zh.jian", "Ma Jian"),
    ("hi", "Hindi", "hi.farooq", "Muhammad Farooq Khan and Muhammad Ahmed"),
    ("es", "Spanish", "es.cortes", "Julio Cortes"),
    ("ar", "Arabic", "quran-simple", "Arabic (simple script)"),
    ("fr", "French", "fr.hamidullah", "Muhammad Hamidullah"),
    ("bn", "Bengali", "bn.bengali", "Muhiuddin Khan"),
    ("pt", "Portuguese", "pt.elhayek", "Samir El-Hayek"),
    ("id", "Indonesian", "id.indonesian", "Indonesian Ministry of Religious Affairs"),
    ("ur", "Urdu", "ur.jalandhry", "Fateh Muhammad Jalandhry"),
]


def fetch(edition_id):
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, edition_id + ".json")
    if os.path.exists(path) and os.path.getsize(path) > 50000:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    print(f"  fetching {edition_id} ...", flush=True)
    req = urllib.request.Request(API.format(edition=edition_id),
                                 headers={"User-Agent": "islamic-database-translations/1.0"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.load(resp)
    if data.get("code") != 200:
        raise RuntimeError(f"{edition_id}: API said {data.get('code')} {data.get('status')}")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False)
    return data


def ayah_map(payload):
    """Return {(surah, ayah): text} from an /quran/{edition} payload."""
    out = {}
    for surah in payload["data"]["surahs"]:
        for ayah in surah["ayahs"]:
            out[(int(surah["number"]), int(ayah["numberInSurah"]))] = ayah["text"]
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    loaded = []
    manifest = {"languages": []}

    for code, label, edition_id, edition_name in EDITIONS:
        try:
            payload = fetch(edition_id)
        except Exception as exc:  # noqa: BLE001 - report and continue with others
            print(f"  FAILED {code} ({edition_id}): {exc}", file=sys.stderr)
            continue
        mapping = ayah_map(payload)
        if len(mapping) != 6236:
            print(f"  warning: {edition_id} has {len(mapping)} ayahs, expected 6236",
                  file=sys.stderr)
        path = os.path.join(OUT, f"{code}_{edition_id.replace('.', '-')}.csv")
        with open(path, "w", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh)
            writer.writerow(["surah_no", "ayah_no_surah", "text"])
            for (s, a), text in sorted(mapping.items()):
                writer.writerow([s, a, text])
        loaded.append((code, label, edition_id, edition_name, mapping))
        manifest["languages"].append({
            "code": code, "language": label, "edition": edition_id,
            "edition_name": edition_name, "ayahs": len(mapping), "file": os.path.basename(path),
        })
        print(f"  {label:10s} {len(mapping):5d} ayahs -> {os.path.basename(path)}")

    combined = os.path.join(OUT, "Quran_translations.csv")
    with open(combined, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["surah_no", "ayah_no_surah"] + [c for c, *_ in loaded])
        keys = sorted(set().union(*[set(m) for *_, m in loaded])) if loaded else []
        for s, a in keys:
            writer.writerow([s, a] + [m.get((s, a), "") for *_, m in loaded])
    manifest["combined_file"] = os.path.basename(combined)
    manifest["total_ayahs"] = 6236
    with open(os.path.join(OUT, "manifest.json"), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=2)

    print(f"\n{len(loaded)}/{len(EDITIONS)} languages written to {OUT}")
    if len(loaded) < len(EDITIONS):
        sys.exit(1)


if __name__ == "__main__":
    main()
