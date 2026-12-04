"""Retrieval over the Qur'an and hadith indices."""
import csv
import json
import os
import re
import threading

import joblib
import numpy as np

import rag_config as cfg

_lock = threading.Lock()
_cache = {}
_translations = None
_translation_meta = None


def _load_jsonl(path):
    rows = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def load(kind="quran"):
    """Load one index into the process cache."""
    with _lock:
        if kind in _cache:
            return _cache[kind]
        if kind == "quran":
            vec, mat, meta = cfg.QURAN_VEC, cfg.QURAN_MAT, cfg.QURAN_META
        else:
            vec, mat, meta = cfg.HADITH_VEC, cfg.HADITH_MAT, cfg.HADITH_META
        if not (os.path.exists(vec) and os.path.exists(mat) and os.path.exists(meta)):
            raise FileNotFoundError(
                f"{kind} index missing. Run: python3 src/rag/rag_index.py")
        bundle = {
            "vectorizer": joblib.load(vec),
            "matrix": joblib.load(mat),
            "meta": _load_jsonl(meta),
        }
        _cache[kind] = bundle
        return bundle


def ready():
    return {
        "quran": all(os.path.exists(p) for p in (cfg.QURAN_VEC, cfg.QURAN_MAT, cfg.QURAN_META)),
        "hadith": all(os.path.exists(p) for p in (cfg.HADITH_VEC, cfg.HADITH_MAT, cfg.HADITH_META)),
    }


def stats():
    out = {}
    for kind in ("quran", "hadith"):
        try:
            bundle = load(kind)
            out[kind] = len(bundle["meta"])
        except FileNotFoundError:
            out[kind] = 0
    return out


TOKEN = re.compile(r"[a-z0-9']+")


def _terms(text):
    return set(TOKEN.findall(text.lower()))


def _trusted(collection):
    name = (collection or "").strip().lower()
    return any(t.lower() in name for t in cfg.TRUSTED_COLLECTIONS)


def search_one(kind, query, limit, strict=True):
    bundle = load(kind)
    vectorizer = bundle["vectorizer"]
    meta = bundle["meta"]
    qvec = vectorizer.transform([query])
    scores = (bundle["matrix"] @ qvec.T).toarray().ravel()
    if not scores.any():
        return []

    # Prefer reports whose own topic or collection matches the query words.
    qterms = _terms(query)
    topic_hints = set()
    for term in qterms:
        topic_hints.update(cfg.QUERY_TOPICS.get(term, []))
    top_idx = np.argpartition(-scores, min(len(scores) - 1, limit * 6))[: limit * 6]

    # A question shaped like "who is Allah" has one content word that appears in
    # thousands of verses, so the best topic match may sit far outside the raw
    # top slice. Pull those in explicitly before re-ranking.
    if kind == "quran" and topic_hints:
        hinted = [i for i, row in enumerate(meta)
                  if any(h in str(row.get("topic", "")).lower() for h in topic_hints)]
        if hinted:
            scores[np.array(hinted)] = np.maximum(scores[np.array(hinted)], 1e-6)
            top_idx = np.unique(np.concatenate([top_idx, np.array(hinted[:300])]))
    top_idx = top_idx[np.argsort(-scores[top_idx])]

    results = []
    for idx in top_idx:
        base = float(scores[idx])
        if base <= 0 and not (kind == "quran" and topic_hints):
            continue
        row = meta[int(idx)]
        if kind == "hadith" and strict and not _trusted(row.get("collection")):
            continue
        haystack = " ".join(str(row.get(k, "")) for k in
                            ("topic", "subtopic", "chapter_name", "surah_name_en",
                             "collection", "narrator"))
        overlap = len(qterms & _terms(haystack))
        score = base * (1.0 + 0.22 * overlap)
        if kind == "quran" and topic_hints:
            topic = str(row.get("topic", "")).lower()
            if any(h in topic for h in topic_hints):
                score *= 2.4
        if kind == "hadith":
            # Prefer graded, well known collections slightly, but never hide others.
            if row.get("grade", "").lower().startswith(("sahih", "hasan")):
                score *= 1.12
        results.append({**row, "score": round(score, 5)})

    results.sort(key=lambda r: -r["score"])
    return results[:limit]


def search(query, kind="all", limit=None, strict=True):
    limit = limit or cfg.TOP_K
    query = (query or "").strip()
    if not query:
        return []
    found = []
    if kind in ("all", "quran"):
        found += search_one("quran", query, limit)
    if kind in ("all", "hadith"):
        found += search_one("hadith", query, max(2, limit // 2 + 2), strict=strict)
    found.sort(key=lambda r: -r["score"])
    # Keep both sources visible in a mixed result set.
    if kind == "all":
        quran = [r for r in found if r["type"] == "quran"][:limit]
        hadith = [r for r in found if r["type"] == "hadith"][:limit]
        mixed = []
        while quran or hadith:
            if quran:
                mixed.append(quran.pop(0))
            if hadith:
                mixed.append(hadith.pop(0))
        return mixed[: limit * 2]
    return found[:limit]


def translations():
    """Return the multi language table keyed by (surah, ayah)."""
    global _translations, _translation_meta
    with _lock:
        if _translations is not None:
            return _translations, _translation_meta
        path = os.path.join(cfg.TRANSLATIONS_DIR, "Quran_translations.csv")
        table = {}
        if os.path.exists(path):
            with open(path, newline="", encoding="utf-8") as fh:
                reader = csv.DictReader(fh)
                langs = [k for k in reader.fieldnames
                         if k not in ("surah_no", "ayah_no_surah")]
                for row in reader:
                    key = (int(row["surah_no"]), int(row["ayah_no_surah"]))
                    table[key] = {k: row.get(k, "") for k in langs}
        manifest_path = os.path.join(cfg.TRANSLATIONS_DIR, "manifest.json")
        meta = []
        if os.path.exists(manifest_path):
            with open(manifest_path, encoding="utf-8") as fh:
                meta = json.load(fh).get("languages", [])
        _translations, _translation_meta = table, meta
        return table, meta


def verse(surah, ayah):
    bundle = load("quran")
    for row in bundle["meta"]:
        if row["surah_no"] == surah and row["ayah_no_surah"] == ayah:
            table, meta = translations()
            return {**row, "translations": table.get((surah, ayah), {}),
                    "languages": meta,
                    "audio_ar": f"/media/ar/{surah:03d}{ayah:03d}.mp3",
                    "audio_en": f"/media/en/{surah:03d}{ayah:03d}.mp3"}
    return None
