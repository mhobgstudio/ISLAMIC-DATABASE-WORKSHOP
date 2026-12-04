#!/usr/bin/env python3
"""Build the vertical family tree of creation as a single offline HTML file.

Inputs
    Tree/tree_data.py      the content model (eras + nodes + references)
    Quran_DB.csv           every ayah, used to resolve and validate references
    data/hadith/editions/*.json canonical hadith editions for citation text

Outputs
    src/tree/index.html                      the app, fully self contained
    Tree/islamic-figures-lineage-hadith.csv  the lineage table used to enrich it

Every Qur'an reference is checked against the corpus. If a single ayah is
missing, the build fails rather than shipping a dead citation.

Usage: python3 src/tree/build_tree.py
"""
import csv
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
QURAN_CSV = os.path.join(ROOT, "data", "Quran_DB.csv")
HADITH_DIR = os.path.join(ROOT, "data", "hadith", "editions")

sys.path.insert(0, HERE)
import tree_data  # noqa: E402

DASHES = {"\u2014": " - ", "\u2013": " - ", "\u2015": " - ", "\u2212": "-"}


def clean(text):
    """Remove em and en dashes, collapse whitespace."""
    if not isinstance(text, str):
        return text
    for bad, good in DASHES.items():
        text = text.replace(bad, good)
    return re.sub(r"[ \t]{2,}", " ", text).strip()


# ------------------------------------------------------------------ quran
def load_quran():
    ayahs = {}
    with open(QURAN_CSV, newline="", encoding="utf-8-sig") as fh:
        for row in csv.DictReader(fh):
            key = (int(row["surah_no"]), int(row["ayah_no_surah"]))
            ayahs[key] = {
                "ar": clean(row["text_ar"]),
                "en": clean(row["text_en_primary"] or row["text_en_yusufali"]),
                "surah_en": clean(row["surah_name_en"]),
                "surah_roman": clean(row["surah_name_roman"]),
            }
    return ayahs


# ------------------------------------------------------------------ hadith
BOOK_META = {
    "bukhari": ("Sahih al-Bukhari", "صحيح البخاري"),
    "muslim": ("Sahih Muslim", "صحيح مسلم"),
    "abudawud": ("Sunan Abi Dawud", "سنن أبي داود"),
    "tirmidhi": ("Jami' al-Tirmidhi", "جامع الترمذي"),
    "nasai": ("Sunan al-Nasa'i", "سنن النسائي"),
    "ibnmajah": ("Sunan Ibn Majah", "سنن ابن ماجه"),
    "ahmad": ("Musnad Ahmad", "مسند أحمد"),
    "ibnhibban": ("Sahih Ibn Hibban", "صحيح ابن حبان"),
}

# Some citations were collected under the numbering of the printed edition.
# These map that number onto the number in the local edition.
HADITH_LOCAL = {
    ("bukhari", 3191): 3191, ("bukhari", 7418): 7418, ("bukhari", 3207): 3207,
    ("bukhari", 3232): 3232, ("bukhari", 3234): 3234, ("bukhari", 3231): 3231,
    ("bukhari", 3265): 3265, ("bukhari", 3198): 3198, ("bukhari", 2452): 2452,
    ("bukhari", 3326): 3326, ("bukhari", 3331): 3331, ("bukhari", 1338): 1338,
    ("bukhari", 3348): 3348, ("bukhari", 4921): 4921, ("bukhari", 461): 461,
    ("bukhari", 6408): 6408, ("bukhari", 3319): 3319, ("bukhari", 3320): 3320,
    ("bukhari", 61): 61, ("bukhari", 2790): 2790, ("bukhari", 3208): 3208,
    ("muslim", 2653): 6749, ("muslim", 174): 432, ("muslim", 770): 1811,
    ("muslim", 450): 1007, ("muslim", 2901): 7285, ("muslim", 7286): 7286,
    ("muslim", 2811): 3691, ("muslim", 2236): 5840, ("muslim", 541): 861,
    ("muslim", 162): 386, ("muslim", 2843): 7179, ("muslim", 2689): 6505,
    ("muslim", 2276): 5967, ("muslim", 2996): 6809, ("muslim", 2814): 6941,
    ("abudawud", 4700): 4700, ("abudawud", 4727): 4727, ("abudawud", 4693): 4693,
    ("abudawud", 2845): 2845,
    ("tirmidhi", 2155): 2155, ("tirmidhi", 1071): 1071, ("tirmidhi", 3231): 3231,
    ("tirmidhi", 18): 18,
}

CACHE = {}


def load_edition(book):
    if book in CACHE:
        return CACHE[book]
    out = {"ara": {}, "eng": {}, "grades": {}}
    for lang in ("ara", "eng"):
        path = os.path.join(HADITH_DIR, f"{lang}-{book}.json")
        if not os.path.exists(path):
            out[lang] = None
            continue
        with open(path, encoding="utf-8") as fh:
            payload = json.load(fh)
        for item in payload.get("hadiths", []):
            num = int(item.get("hadithnumber", 0) or 0)
            out[lang][num] = item
            if lang == "eng":
                grades = item.get("grades") or []
                if grades:
                    out["grades"][num] = ", ".join(
                        f"{g.get('grade', '')}" for g in grades if g.get("grade"))
    CACHE[book] = out
    return out


def resolve_hadith(ref):
    book = ref["book"]
    num = HADITH_LOCAL.get((book, ref["num"]), ref["num"])
    name, name_ar = BOOK_META.get(book, (book.title(), ""))
    edition = load_edition(book) if book in BOOK_META and os.path.exists(
        os.path.join(HADITH_DIR, f"eng-{book}.json")) else None
    text_en = clean(ref.get("text", ""))
    text_ar = ""
    grade = ""
    found = False
    if edition:
        eng = (edition["eng"] or {}).get(num)
        ara = (edition["ara"] or {}).get(num)
        if eng and eng.get("text"):
            text_en = clean(eng["text"])
            found = True
        if ara and ara.get("text"):
            text_ar = clean(ara["text"])
        grade = edition["grades"].get(num, "")
    if not grade and book in ("bukhari", "muslim"):
        grade = "In the book's own grading"
    return {
        "book": book,
        "name": name,
        "name_ar": name_ar,
        "number": num,
        "cited_as": ref["num"],
        "text_en": text_en,
        "text_ar": text_ar,
        "grade": grade,
        "resolved": found,
    }


# ------------------------------------------------------------------ walk
def build_nodes():
    quran = load_quran()
    missing = []
    nodes = []
    counter = [0]

    def walk(node, parent_id, parent_chain):
        idx = counter[0]
        counter[0] += 1
        nid = f"n{idx}"
        refs = []
        for surah, first, last in node["q"]:
            for ayah in range(first, last + 1):
                data = quran.get((surah, ayah))
                if not data:
                    missing.append((node["en"], surah, ayah))
                    continue
                refs.append({
                    "surah": surah, "ayah": ayah,
                    "surah_en": data["surah_en"], "surah_roman": data["surah_roman"],
                    "ar": data["ar"], "en": data["en"],
                    "ref": f"{surah}:{ayah}",
                })
        hadiths = [resolve_hadith(h) for h in node["h"]]
        entry = {
            "id": nid,
            "parent": parent_id,
            "era": node["era"],
            "en": clean(node["en"]),
            "ar": clean(node["ar"]),
            "short": clean(node["short"]),
            "note": clean(node["note"]),
            "quran": refs,
            "hadith": hadiths,
            "children": [],
            "chain": parent_chain,
            "depth": len(parent_chain),
        }
        nodes.append(entry)
        position = len(nodes) - 1
        for child in node["children"]:
            child_id = walk(child, nid, parent_chain + [clean(node["en"])])
            nodes[position]["children"].append(child_id)
        return nid

    root_id = walk(tree_data.TREE, None, [])

    if missing:
        print("ERROR: references not found in Quran_DB.csv:", file=sys.stderr)
        for name, s, a in missing:
            print(f"  {name}: {s}:{a}", file=sys.stderr)
        sys.exit(1)

    return nodes, root_id


def era_groups(nodes, root_id):
    """Attach era pseudo nodes between the root and the top level kinds."""
    eras = []
    for era in tree_data.ERAS:
        eras.append({
            "id": f"era{era['n']}",
            "n": era["n"],
            "title": clean(era["title"]),
            "ar": clean(era["ar"]),
            "span": clean(era["span"]),
            "note": clean(era["note"]),
            "kind": "era",
        })
    root = next(n for n in nodes if n["id"] == root_id)
    root["kind"] = "root"
    for node in nodes:
        node.setdefault("kind", "figure")
    for era in tree_data.ERAS[1:]:
        members = [n for n in nodes if n["era"] == era["n"] and
                   (n["parent"] == root_id or n["parent"] is None)]
        members.sort(key=lambda n: nodes.index(n))
        eras[era["n"]]["children"] = [n["id"] for n in members]
        for m in members:
            m["parent"] = eras[era["n"]]["id"]
    root["children"] = [f"era{i}" for i in range(1, len(tree_data.ERAS))]
    root["era_children"] = list(root["children"])
    return eras


# ------------------------------------------------------------------ lineage csv
def write_lineage(nodes):
    path = os.path.join(HERE, "islamic-figures-lineage-hadith.csv")
    rows = []
    by_id = {n["id"]: n for n in nodes}
    for node in nodes:
        if node["kind"] != "figure":
            continue
        parent = by_id.get(node["parent"])
        if parent is None or parent.get("kind") != "figure":
            continue
        quran_refs = "; ".join(q["ref"] for q in node["quran"][:3])
        hadith_refs = "; ".join(
            f"{h['name']} {h['number']}" for h in node["hadith"][:3])
        narration = next((h["text_en"] for h in node["hadith"] if h["text_en"]), "")
        rows.append({
            "figure": node["en"],
            "arabic": node["ar"],
            "descends_from": parent["en"],
            "era": node["era"],
            "era_title": next(e["title"] for e in tree_data.ERAS if e["n"] == node["era"]),
            "quran_refs": quran_refs,
            "hadith_refs": hadith_refs,
            "hadith_text": narration,
            "note": node["note"],
        })
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    return path, len(rows)


# ------------------------------------------------------------------ template
HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Shajarat al-Khalq · The Family Tree of Creation</title>
<meta name="description" content="A vertical, chronological tree of every kind of creation named in the Qur'an and the authentic hadith, with each reference checked against a local corpus.">
<style>
@font-face{font-family:"Amiri";src:url("../fonts/Amiri-Regular.ttf") format("truetype");font-weight:400;font-display:swap}
@font-face{font-family:"Amiri";src:url("../fonts/Amiri-Bold.ttf") format("truetype");font-weight:700;font-display:swap}
@font-face{font-family:"Cormorant Garamond";src:url("../fonts/CormorantGaramond-Regular.ttf") format("truetype");font-weight:300 600;font-display:swap}
:root{
  --ink:#04070c; --ink2:#070d16; --ink3:#0b1220;
  --gold:#c9a253; --gold2:#e8cf94; --gold-dim:rgba(201,162,83,.35);
  --ivory:#ece4d3; --muted:#9a9686; --muted2:#7b7768;
  --line:rgba(201,162,83,.16);
  --serif:"Cormorant Garamond",Georgia,serif;
  --ui:"Inter",system-ui,-apple-system,"Segoe UI",sans-serif;
  --ar:"Amiri","Scheherazade New","Noto Naskh Arabic",serif;
  --panel:420px;
  --e1:#c9a253; --e2:#6fa8a0; --e3:#b08ac4; --e4:#c98f5a;
  --e5:#8fae6a; --e6:#c96a86; --e7:#6d8fc9; --e8:#a8a8b8;
}
*{box-sizing:border-box}
html,body{margin:0;height:100%;background:var(--ink);color:var(--ivory);font-family:var(--ui);overflow:hidden}
body{overscroll-behavior:none;-webkit-tap-highlight-color:transparent}
#stage{position:fixed;inset:0;background:
  radial-gradient(120% 90% at 50% -10%,rgba(201,162,83,.10),transparent 55%),
  radial-gradient(80% 70% at 10% 110%,rgba(109,143,201,.08),transparent 60%),
  linear-gradient(#04070c,#060b13 55%,#04070c)}
#app{position:absolute;inset:0;touch-action:none;cursor:grab}
#app.dragging{cursor:grabbing}
#app svg{width:100%;height:100%;display:block;overflow:visible}
.vignette{pointer-events:none;position:fixed;inset:0;z-index:4;
  background:radial-gradient(115% 85% at 50% 45%,transparent 55%,rgba(2,4,8,.72) 100%)}

/* ---------------- top bar ---------------- */
.topbar{position:fixed;top:0;left:0;right:0;z-index:12;display:flex;align-items:center;gap:14px;
  padding:14px clamp(14px,2.4vw,30px);pointer-events:none;
  background:linear-gradient(rgba(4,7,12,.92),rgba(4,7,12,.55) 60%,transparent)}
.brand{pointer-events:auto;display:flex;align-items:baseline;gap:12px;min-width:0}
.brand h1{font-family:var(--serif);font-weight:400;font-size:clamp(17px,2.1vw,25px);
  letter-spacing:.02em;margin:0;white-space:nowrap}
.brand .sub{font-size:10px;letter-spacing:.22em;text-transform:uppercase;color:var(--muted2);
  white-space:nowrap}
.brand .ar{font-family:var(--ar);color:var(--gold);font-size:clamp(15px,1.9vw,21px)}
.spacer{flex:1}
.searchwrap{pointer-events:auto;position:relative;display:flex;align-items:center;
  background:rgba(12,18,28,.86);border:1px solid var(--line);border-radius:999px;
  padding:7px 14px;gap:8px;backdrop-filter:blur(10px);max-width:min(340px,42vw)}
.searchwrap input{background:none;border:0;outline:0;color:var(--ivory);font:inherit;
  font-size:13px;width:100%;min-width:60px}
.searchwrap input::placeholder{color:var(--muted2)}
.searchwrap svg{flex:none;opacity:.6}
#results{position:absolute;top:calc(100% + 8px);left:0;right:0;max-height:46vh;overflow:auto;
  background:rgba(9,14,22,.98);border:1px solid var(--line);border-radius:12px;display:none;
  box-shadow:0 24px 60px rgba(0,0,0,.6)}
#results.open{display:block}
#results button{display:block;width:100%;text-align:left;background:none;border:0;
  padding:10px 14px;color:var(--ivory);font:inherit;font-size:13px;cursor:pointer;
  border-bottom:1px solid rgba(201,162,83,.07)}
#results button:hover,#results button.sel{background:rgba(201,162,83,.10)}
#results .r-era{color:var(--muted2);font-size:10px;letter-spacing:.14em;text-transform:uppercase}
.ctl{pointer-events:auto;display:flex;gap:6px}
.ctl button{width:36px;height:36px;border-radius:10px;border:1px solid var(--line);
  background:rgba(12,18,28,.86);color:var(--ivory);cursor:pointer;font-size:15px;
  display:grid;place-items:center;backdrop-filter:blur(10px);transition:.2s}
.ctl button:hover{border-color:var(--gold-dim);color:var(--gold2)}
.ctl button.on{background:rgba(201,162,83,.18);border-color:var(--gold);color:var(--gold2)}

/* ---------------- era rail ---------------- */
.rail{position:fixed;left:clamp(10px,1.6vw,22px);top:50%;transform:translateY(-50%);
  z-index:11;display:flex;flex-direction:column;gap:2px;pointer-events:none}
.rail .item{pointer-events:auto;display:flex;align-items:center;gap:9px;cursor:pointer;
  padding:5px 8px;border-radius:8px;background:none;border:0;color:var(--muted);
  font:inherit;font-size:10.5px;letter-spacing:.2em;text-transform:uppercase;text-align:left;
  transition:color .2s,background .2s;max-width:190px}
.rail .item .dot{width:6px;height:6px;border-radius:50%;flex:none;background:var(--e,var(--gold))}
.rail .item .lbl{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;opacity:0;
  transform:translateX(-4px);transition:.25s}
.rail .item:hover{color:var(--ivory);background:rgba(201,162,83,.08)}
.rail .item:hover .lbl,.rail .item.active .lbl{opacity:1;transform:none}
.rail .item.active{color:var(--gold2)}
.rail .ln{position:absolute;left:11px;top:6px;bottom:6px;width:1px;background:var(--line);z-index:-1}

/* ---------------- svg ---------------- */
.link{fill:none;stroke:rgba(201,162,83,.22);stroke-width:1.4;transition:stroke .3s,opacity .3s}
.link.hi{stroke:rgba(232,207,148,.75);stroke-width:2}
.band{opacity:0;transition:opacity .5s}
.band.on{opacity:1}
.band rect{fill:rgba(255,255,255,.012);stroke:rgba(201,162,83,.10);stroke-width:1}
.band .band-tint{fill:var(--tint);opacity:.05;border-radius:18px}
.band-label{cursor:pointer}
.band-label text{font-family:var(--ui);letter-spacing:.24em;text-transform:uppercase;fill:var(--muted)}
.band-label:hover text{fill:var(--gold2)}
.band-label .hit{fill:transparent}

.node{cursor:pointer}
.node .card{fill:rgba(10,16,25,.92);stroke:rgba(201,162,83,.22);stroke-width:1;
  rx:11;transition:stroke .25s,fill .25s}
.node:hover .card{stroke:var(--gold);fill:rgba(16,24,36,.97)}
.node.sel .card{stroke:var(--gold2);stroke-width:2}
.node .accent{fill:var(--c);opacity:.85}
.node .nm{fill:var(--ivory);font-family:var(--ui);font-size:12.5px;font-weight:400;
  letter-spacing:.01em}
.node .ar{fill:var(--gold);font-family:var(--ar);font-size:12px;opacity:.82}
.node .ct{fill:var(--muted2);font-family:var(--ui);font-size:9px;letter-spacing:.08em}
.node .glow{fill:var(--gold);opacity:0;transition:opacity 1.6s ease-out}
.node.lit .glow{opacity:1;transition:opacity .12s ease-in}
.node.root .card{fill:rgba(20,26,20,.6);stroke:rgba(201,162,83,.5)}
.node.root .nm{font-family:var(--serif);font-size:19px;fill:var(--gold2)}
.node.era .card{fill:rgba(12,18,28,.9);stroke:rgba(201,162,83,.3)}
.node.era .nm{font-family:var(--serif);font-size:15.5px;fill:var(--gold2)}
.node .toggle{fill:none;stroke:var(--muted);stroke-width:1.6}
.node .toggle-box{fill:rgba(201,162,83,.10);stroke:rgba(201,162,83,.25);rx:5}
.node .count{fill:var(--muted);font-family:var(--ui);font-size:9.5px}

/* far zoom keeps names readable */
#app.far .node .ar,#app.far .node .ct,#app.far .node .toggle-box{display:none}
#app.far .node .nm{font-size:15px}
#app.far .node.era .nm{font-size:17px}
#app.far .band-label text{font-size:13px}

/* ---------------- sidebar ---------------- */
#panel{position:fixed;top:0;right:0;bottom:0;width:min(var(--panel),94vw);z-index:20;
  background:linear-gradient(180deg,rgba(8,13,21,.985),rgba(5,9,15,.99));
  border-left:1px solid var(--line);transform:translateX(102%);transition:transform .45s cubic-bezier(.22,.9,.24,1);
  display:flex;flex-direction:column;box-shadow:-30px 0 80px rgba(0,0,0,.5)}
#panel.open{transform:none}
.p-head{padding:22px 24px 16px;border-bottom:1px solid var(--line);position:relative;flex:none}
.p-era{font-size:9.5px;letter-spacing:.24em;text-transform:uppercase;color:var(--muted2);margin-bottom:10px}
.p-era b{color:var(--gold);font-weight:500}
.p-title{font-family:var(--serif);font-weight:400;font-size:clamp(22px,2.6vw,29px);
  line-height:1.15;margin:0 0 6px;padding-right:34px}
.p-ar{font-family:var(--ar);color:var(--gold);font-size:20px;line-height:1.7;direction:rtl}
.p-close{position:absolute;top:18px;right:18px;width:32px;height:32px;border-radius:8px;
  border:1px solid var(--line);background:none;color:var(--muted);cursor:pointer;font-size:16px}
.p-close:hover{color:var(--gold2);border-color:var(--gold-dim)}
.p-body{overflow-y:auto;padding:18px 24px 40px;flex:1;scrollbar-width:thin}
.p-note{font-size:13.5px;line-height:1.75;color:#c9c3b4;margin:0 0 22px}
.sect{margin-bottom:24px}
.sect-h{display:flex;align-items:center;gap:10px;font-size:9.5px;letter-spacing:.24em;
  text-transform:uppercase;color:var(--muted2);margin-bottom:12px}
.sect-h:after{content:"";flex:1;height:1px;background:var(--line)}
.cite{border:1px solid var(--line);border-radius:10px;padding:12px 13px;margin-bottom:10px;
  background:rgba(255,255,255,.014)}
.cite .ref{font-size:10px;letter-spacing:.1em;color:var(--gold);text-transform:uppercase;
  margin-bottom:8px;display:flex;justify-content:space-between;gap:8px}
.cite .ref .grade{color:var(--muted2);letter-spacing:.04em;text-transform:none}
.cite .q-ar{font-family:var(--ar);font-size:17.5px;line-height:2;direction:rtl;text-align:right;
  color:#efe6d2;margin-bottom:8px}
.cite .q-en{font-size:12.8px;line-height:1.68;color:#bdb7a8}
.cite .h-ar{font-family:var(--ar);font-size:15px;line-height:1.95;direction:rtl;text-align:right;
  color:#e6dcc6;margin-bottom:8px;max-height:112px;overflow:auto}
.cite .h-en{font-size:12.8px;line-height:1.68;color:#bdb7a8;max-height:190px;overflow:auto}
.chain{display:flex;flex-wrap:wrap;gap:6px;font-size:11px;color:var(--muted)}
.chain span{background:rgba(201,162,83,.08);border:1px solid var(--line);border-radius:6px;
  padding:4px 8px}
.kids{display:flex;flex-direction:column;gap:6px}
.kids button{text-align:left;background:rgba(255,255,255,.02);border:1px solid var(--line);
  border-radius:8px;padding:9px 11px;color:var(--ivory);font:inherit;font-size:12.5px;
  cursor:pointer;display:flex;justify-content:space-between;gap:10px;align-items:center}
.kids button:hover{border-color:var(--gold-dim);background:rgba(201,162,83,.07)}
.kids .k-ar{font-family:var(--ar);color:var(--gold);font-size:13px}
.p-nav{display:flex;gap:8px;padding:12px 24px;border-top:1px solid var(--line);flex:none;
  background:rgba(4,7,12,.8)}
.p-nav button{flex:1;background:none;border:1px solid var(--line);border-radius:8px;
  color:var(--muted);font:inherit;font-size:11.5px;padding:8px;cursor:pointer;
  letter-spacing:.06em;transition:.2s}
.p-nav button:hover{color:var(--gold2);border-color:var(--gold-dim)}

/* ---------------- tip ---------------- */
#tip{position:fixed;z-index:30;pointer-events:none;max-width:330px;padding:13px 15px;
  background:rgba(8,13,21,.97);border:1px solid var(--gold-dim);border-radius:10px;
  box-shadow:0 18px 50px rgba(0,0,0,.6);opacity:0;transform:translateY(6px);
  transition:opacity .18s,transform .18s}
#tip.on{opacity:1;transform:none}
#tip .t{font-family:var(--serif);font-size:16px;color:var(--gold2);margin-bottom:3px}
#tip .a{font-family:var(--ar);color:var(--gold);font-size:13px;margin-bottom:6px;direction:rtl;text-align:right}
#tip .s{font-size:9px;letter-spacing:.2em;text-transform:uppercase;color:var(--muted2);margin-bottom:7px}
#tip .n{font-size:11.8px;line-height:1.6;color:#b5b0a2}

/* ---------------- intro ---------------- */
#intro{position:fixed;inset:0;z-index:40;display:grid;place-items:center;background:rgba(3,6,10,.94);
  transition:opacity .6s;padding:24px}
#intro.gone{opacity:0;pointer-events:none}
#intro .card{max-width:520px;text-align:center}
#intro h2{font-family:var(--serif);font-weight:400;font-size:clamp(22px,3.4vw,34px);margin:0 0 6px;color:var(--gold2)}
#intro .ar{font-family:var(--ar);color:var(--gold);font-size:24px;margin-bottom:16px}
#intro p{font-size:13.5px;line-height:1.8;color:#b8b2a3;margin:0 0 20px}
#intro button{background:rgba(201,162,83,.12);border:1px solid var(--gold-dim);color:var(--gold2);
  font:inherit;font-size:12px;letter-spacing:.18em;text-transform:uppercase;padding:12px 22px;
  border-radius:8px;cursor:pointer}
#intro button:hover{background:rgba(201,162,83,.2)}
#stats{font-size:10.5px;letter-spacing:.14em;text-transform:uppercase;color:var(--muted2);margin-top:18px}

.hint{position:fixed;bottom:16px;left:50%;transform:translateX(-50%);z-index:9;
  font-size:10px;letter-spacing:.2em;text-transform:uppercase;color:var(--muted2);
  pointer-events:none;transition:opacity .6s;white-space:nowrap}
.hint.gone{opacity:0}

@media (max-width:900px){
  .rail{display:none}
  .brand .sub{display:none}
  :root{--panel:100vw}
  #panel{width:100vw;top:auto;height:88vh;border-left:0;border-top:1px solid var(--line);
    border-radius:18px 18px 0 0;transform:translateY(102%)}
  #panel.open{transform:none}
  .hint{bottom:10px;font-size:9px}
  .searchwrap{max-width:44vw}
}
@media (max-width:560px){
  .brand .ar{display:none}
  .brand h1{font-size:16px}
  .ctl button{width:32px;height:32px}
  .topbar{padding:10px 12px;gap:8px}
}
@media (prefers-reduced-motion:reduce){
  *{transition:none!important;animation:none!important}
}
</style>
</head>
<body>
<div id="stage"></div>
<div class="vignette"></div>

<div class="topbar">
  <div class="brand">
    <h1>Shajarat al-Khalq</h1>
    <span class="ar">شجرة الخلق</span>
    <span class="sub">The tree of creation</span>
  </div>
  <div class="spacer"></div>
  <div class="searchwrap">
    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.6-3.6"/></svg>
    <input id="q" type="search" placeholder="Search creation" autocomplete="off" aria-label="Search the tree">
    <div id="results" role="listbox"></div>
  </div>
  <div class="ctl">
    <button id="zin" title="Zoom in" aria-label="Zoom in">+</button>
    <button id="zout" title="Zoom out" aria-label="Zoom out">−</button>
    <button id="zfit" title="Fit to screen" aria-label="Fit to screen">⤢</button>
    <button id="pulse" title="Creation sequence" aria-label="Creation sequence" aria-pressed="true">✦</button>
  </div>
</div>

<nav class="rail" id="rail" aria-label="Chronological eras"></nav>

<div id="app" aria-label="Family tree of creation">
  <svg id="svg" role="img"></svg>
</div>

<div id="tip" role="tooltip"></div>

<aside id="panel" aria-hidden="true">
  <div class="p-head">
    <div class="p-era" id="p-era"></div>
    <h2 class="p-title" id="p-title"></h2>
    <div class="p-ar" id="p-ar"></div>
    <button class="p-close" id="p-close" aria-label="Close">✕</button>
  </div>
  <div class="p-body" id="p-body"></div>
  <div class="p-nav">
    <button id="p-prev">← Previous</button>
    <button id="p-next">Next →</button>
  </div>
</aside>

<div class="hint" id="hint">Drag to move · scroll or pinch to zoom · click a name</div>

<div id="intro">
  <div class="card">
    <h2>Shajarat al-Khalq</h2>
    <div class="ar">شجرة الخلق</div>
    <p>Every kind of creation named in the Qur'an and the authentic hadith, ordered
       from the first realities to the Day of Judgement. Each entry carries the verses
       and reports it rests on.</p>
    <button id="enter">Enter the tree</button>
    <div id="stats"></div>
  </div>
</div>

<script>
const DATA = __DATA__;

/* ---------------------------------------------------------------- model */
const nodes = DATA.nodes;
const eras = DATA.eras;
const byId = new Map(nodes.map(n => [n.id, n]));
eras.forEach(e => byId.set(e.id, e));
const root = byId.get(DATA.root);

const NODE_W = 168, NODE_H = 58, GAP_X = 26, LEVEL_H = 108;
const ERA_W = 232, ERA_H = 76;
const state = {
  k: 1, x: 0, y: 0,
  open: new Set(),          // expanded era ids
  selected: null,
  pulse: true,
  savedView: null
};

/* ---------------------------------------------------------------- layout */
function childrenOf(n){
  if(n.kind === 'era') return state.open.has(n.id) ? n.children.map(id => byId.get(id)) : [];
  if(n.kind === 'root') return n.children.map(id => byId.get(id));
  return (n.children || []).map(id => byId.get(id));
}
function visible(n){ return n; }

function measure(n, seen){
  const kids = childrenOf(n).filter(k => k.kind !== 'era');
  const width = n.kind === 'era' ? ERA_W : NODE_W;
  if(!kids.length) return { w: width, h: 0 };
  let total = 0;
  kids.forEach((k, i) => { total += measure(k, seen).w + (i ? GAP_X : 0); });
  return { w: Math.max(width, total), h: 0 };
}

const pos = new Map();
function place(n, left, depth){
  const kids = childrenOf(n);
  const mew = n.kind === 'era' ? ERA_W : NODE_W;
  const meh = n.kind === 'era' ? ERA_H : NODE_H;
  let cx, childWidths = [];
  if(kids.length){
    childWidths = kids.map(k => measure(k));
    const total = childWidths.reduce((a, b) => a + b.w, 0) + GAP_X * (kids.length - 1);
    let cur = left + (total - measure(n).w) / 2 + (measure(n).w - total) / 2;
    cur = left + (measure(n).w - total) / 2;
    const start = cur;
    kids.forEach((k, i) => {
      place(k, cur, depth + 1);
      cur += childWidths[i].w + GAP_X;
    });
    cx = start + total / 2;
  } else {
    cx = left + measure(n).w / 2;
  }
  pos.set(n.id, { x: cx, y: depth * LEVEL_H, w: mew, h: meh, depth });
  return pos.get(n.id);
}

let scene = { minX: 0, maxX: 0, minY: 0, maxY: 0 };
function layout(){
  pos.clear();
  const m = measure(root);
  place(root, 0, 0);
  let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
  pos.forEach(p => {
    minX = Math.min(minX, p.x - p.w / 2); maxX = Math.max(maxX, p.x + p.w / 2);
    minY = Math.min(minY, p.y - p.h / 2); maxY = Math.max(maxY, p.y + p.h / 2);
  });
  scene = { minX, maxX, minY, maxY };
}

/* ---------------------------------------------------------------- render */
const svg = document.getElementById('svg');
const app = document.getElementById('app');
const NS = 'http://www.w3.org/2000/svg';
const gRoot = document.createElementNS(NS, 'g');
gRoot.setAttribute('id', 'world');
svg.appendChild(gRoot);

const gBands = document.createElementNS(NS, 'g');
const gLinks = document.createElementNS(NS, 'g');
const gNodes = document.createElementNS(NS, 'g');
gRoot.append(gBands, gLinks, gNodes);

const ERA_COLOR = ['#c9a253','#c9a253','#6fa8a0','#b08ac4','#c98f5a','#8fae6a','#c96a86','#6d8fc9','#a8a8b8'];

function el(tag, attrs, parent){
  const e = document.createElementNS(NS, tag);
  for(const k in attrs) e.setAttribute(k, attrs[k]);
  if(parent) parent.appendChild(e);
  return e;
}

function wrap(text, max){
  const words = String(text).split(/\s+/);
  const lines = []; let line = '';
  for(const w of words){
    if((line + ' ' + w).trim().length > max && line){
      lines.push(line.trim()); line = w;
    } else line = (line + ' ' + w).trim();
  }
  if(line) lines.push(line);
  return lines.slice(0, 2);
}

function eraColor(n){
  if(n.kind === 'era') return ERA_COLOR[n.n] || '#c9a253';
  let cur = n; let guard = 0;
  while(cur && cur.kind !== 'era' && guard++ < 30) cur = byId.get(cur.parent);
  return cur ? (ERA_COLOR[cur.n] || '#c9a253') : '#c9a253';
}

function render(){
  gBands.innerHTML = ''; gLinks.innerHTML = ''; gNodes.innerHTML = '';

  // era bands
  eras.filter(e => e.n > 0).forEach(era => {
    const memberPos = [];
    const collect = (id) => {
      const p = pos.get(id); if(p) memberPos.push(p);
      const n = byId.get(id);
      (n.children || []).forEach(cid => { if(pos.get(cid)) collect(cid); });
    };
    if(!state.open.has(era.id)){
      const p = pos.get(era.id);
      if(p) memberPos.push(p);
    } else {
      collect(era.id);
    }
    if(!memberPos.length) return;
    const minX = Math.min(...memberPos.map(p => p.x - p.w / 2)) - 16;
    const maxX = Math.max(...memberPos.map(p => p.x + p.w / 2)) + 16;
    const minY = Math.min(...memberPos.map(p => p.y - p.h / 2)) - 14;
    const maxY = Math.max(...memberPos.map(p => p.y + p.h / 2)) + 18;
    const g = el('g', { class: 'band on', style: `--tint:${ERA_COLOR[era.n]}` }, gBands);
    el('rect', { x: minX, y: minY, width: maxX - minX, height: maxY - minY, rx: 18,
                 fill: 'rgba(255,255,255,.012)', stroke: 'rgba(201,162,83,.10)' }, g);
    el('rect', { class: 'band-tint', x: minX, y: minY, width: maxX - minX,
                 height: maxY - minY, rx: 18 }, g);
  });

  // links
  const all = [];
  const walk = (n) => { all.push(n); childrenOf(n).forEach(walk); };
  walk(root);
  all.forEach(n => {
    const a = pos.get(n.id); if(!a) return;
    childrenOf(n).forEach(k => {
      const b = pos.get(k.id); if(!b) return;
      const x1 = a.x, y1 = a.y + a.h / 2, x2 = b.x, y2 = b.y - b.h / 2;
      const my = (y1 + y2) / 2;
      el('path', { class: 'link', d: `M${x1},${y1} C${x1},${my} ${x2},${my} ${x2},${y2}` }, gLinks);
    });
  });

  // nodes
  all.forEach(n => {
    const p = pos.get(n.id); if(!p) return;
    const g = el('g', { class: 'node ' + n.kind, transform: `translate(${p.x},${p.y})`,
                        'data-id': n.id, tabindex: 0, role: 'button' }, gNodes);
    const w = p.w, h = p.h;
    el('rect', { class: 'glow', x: -w / 2 - 5, y: -h / 2 - 5, width: w + 10, height: h + 10,
                 rx: 15, filter: 'blur(9px)', opacity: 0 }, g);
    el('rect', { class: 'card', x: -w / 2, y: -h / 2, width: w, height: h }, g);
    el('rect', { class: 'accent', x: -w / 2, y: -h / 2 + 9, width: 2.5, height: h - 18, rx: 2,
                 style: `--c:${eraColor(n)}` }, g);

    const isEra = n.kind === 'era';
    const label = n.en;
    const lines = wrap(isEra ? n.title : label, isEra ? 26 : 21);
    const startY = (!isEra && n.ar) ? -h / 2 + 20 : -h / 2 + (lines.length > 1 ? 18 : 24);
    lines.forEach((ln, i) => {
      const t = el('text', { class: 'nm', x: -w / 2 + 13, y: startY + i * 15 }, g);
      t.textContent = ln;
    });
    if(!isEra && n.ar){
      const t = el('text', { class: 'ar', x: w / 2 - 12, y: h / 2 - 10, 'text-anchor': 'end' }, g);
      t.textContent = n.ar;
    }
    if(isEra){
      const count = countAll(n);
      const t = el('text', { class: 'count', x: -w / 2 + 13, y: h / 2 - 13 }, g);
      t.textContent = `${count} entries · ${n.span}`;
      const bx = w / 2 - 22, by = -h / 2 + 12;
      el('rect', { class: 'toggle-box', x: bx, y: by, width: 14, height: 14, rx: 4 }, g);
      el('path', { class: 'toggle',
        d: state.open.has(n.id) ? `M${bx+3.5},${by+7} h7` : `M${bx+7},${by+3.5} v7 M${bx+3.5},${by+7} h7` }, g);
    } else if(n.quran.length || n.hadith.length){
      const t = el('text', { class: 'ct', x: w / 2 - 12, y: h / 2 - 10, 'text-anchor': 'end' }, g);
      t.textContent = `${n.quran.length}q${n.hadith.length ? ' · ' + n.hadith.length + 'h' : ''}`;
    }
    if(n.children.length && n.kind !== 'era'){
      const t = el('text', { class: 'ct', x: -w / 2 + 13, y: h / 2 - 10 }, g);
      t.textContent = n.children.length + ' under';
    }
    if(state.selected === n.id) g.classList.add('sel');
  });
}

function countAll(n){
  let c = 0;
  const walk = (x) => { c++; (x.children || []).forEach(id => { const k = byId.get(id); if(k) walk(k); }); };
  (n.children || []).forEach(id => { const k = byId.get(id); if(k) walk(k); });
  return c;
}

/* ---------------------------------------------------------------- camera */
function apply(){
  gRoot.setAttribute('transform', `translate(${state.x},${state.y}) scale(${state.k})`);
  app.classList.toggle('far', state.k < 0.52);
}
function fit(padding = 70){
  const vw = window.innerWidth, vh = window.innerHeight;
  const top = 86, bottom = 40;
  const availW = vw - padding * 2 - (panelOpen() ? Math.min(420, vw * 0.4) : 0);
  const availH = vh - top - bottom;
  const w = scene.maxX - scene.minX, h = scene.maxY - scene.minY;
  const k = Math.min(availW / w, availH / h, 1.35);
  state.k = Math.max(0.045, k);
  state.x = (vw - (panelOpen() ? Math.min(420, vw * 0.4) : 0)) / 2 - ((scene.minX + scene.maxX) / 2) * state.k;
  state.y = top + availH / 2 - ((scene.minY + scene.maxY) / 2) * state.k;
  apply();
}
function zoomAt(factor, cx, cy){
  const k2 = Math.min(3, Math.max(0.045, state.k * factor));
  if(k2 === state.k) return;
  state.x = cx - (cx - state.x) * (k2 / state.k);
  state.y = cy - (cy - state.y) * (k2 / state.k);
  state.k = k2;
  apply();
}
function panelOpen(){ return document.getElementById('panel').classList.contains('open'); }
function focusNode(id, opts = {}){
  const p = pos.get(id); if(!p) return;
  const vw = window.innerWidth, vh = window.innerHeight;
  const k = opts.k || Math.max(0.75, Math.min(1.4, state.k));
  const offX = panelOpen() && vw > 900 ? 210 : 0;
  state.k = k;
  state.x = vw / 2 - offX - p.x * k;
  state.y = vh / 2 - p.y * k;
  apply();
}

/* ---------------------------------------------------------------- interactions */
let drag = null;
app.addEventListener('pointerdown', e => {
  if(e.target.closest('.node')) return;
  drag = { x: e.clientX, y: e.clientY, sx: state.x, sy: state.y, moved: false };
  app.classList.add('dragging');
  app.setPointerCapture(e.pointerId);
});
app.addEventListener('pointermove', e => {
  if(!drag) return;
  const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
  if(Math.abs(dx) + Math.abs(dy) > 3) drag.moved = true;
  state.x = drag.sx + dx; state.y = drag.sy + dy;
  apply();
});
app.addEventListener('pointerup', e => {
  app.classList.remove('dragging');
  drag = null;
});
app.addEventListener('wheel', e => {
  e.preventDefault();
  zoomAt(e.deltaY < 0 ? 1.12 : 0.89, e.clientX, e.clientY);
}, { passive: false });

let pinch = null;
app.addEventListener('touchstart', e => {
  if(e.touches.length === 2){
    const [a, b] = e.touches;
    pinch = { d: Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY), k: state.k,
              cx: (a.clientX + b.clientX) / 2, cy: (a.clientY + b.clientY) / 2 };
  }
}, { passive: true });
app.addEventListener('touchmove', e => {
  if(e.touches.length === 2 && pinch){
    const [a, b] = e.touches;
    const d = Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY);
    const factor = d / pinch.d;
    const target = Math.min(3, Math.max(0.045, pinch.k * factor));
    zoomAt(target / state.k, pinch.cx, pinch.cy);
  }
}, { passive: true });
app.addEventListener('touchend', () => { pinch = null; }, { passive: true });

gNodes.addEventListener('click', e => {
  const g = e.target.closest('.node'); if(!g) return;
  const n = byId.get(g.dataset.id);
  if(!n) return;
  if(n.kind === 'era'){
    if(state.open.has(n.id)) state.open.delete(n.id); else state.open.add(n.id);
    layout(); render(); fit(); markRail();
    return;
  }
  select(n.id);
});
gNodes.addEventListener('keydown', e => {
  if(e.key === 'Enter' || e.key === ' '){
    e.preventDefault();
    const g = e.target.closest('.node');
    if(g) g.dispatchEvent(new MouseEvent('click', { bubbles: true }));
  }
});

/* ---------------------------------------------------------------- detail */
function select(id){
  const n = byId.get(id); if(!n) return;
  state.selected = id;
  if(!panelOpen()) state.savedView = { k: state.k, x: state.x, y: state.y };
  render();
  paintPanel(n);
  const panel = document.getElementById('panel');
  panel.classList.add('open');
  panel.setAttribute('aria-hidden', 'false');
  // zoom out completely so the whole shape stays readable beside the panel
  setTimeout(() => fit(40), 30);
}
function closePanel(){
  const panel = document.getElementById('panel');
  panel.classList.remove('open');
  panel.setAttribute('aria-hidden', 'true');
  if(state.savedView){
    Object.assign(state, state.savedView); state.savedView = null; apply();
  }
  state.selected = null; render();
}
document.getElementById('p-close').addEventListener('click', closePanel);

function escape_(s){ return String(s == null ? '' : s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])); }

function paintPanel(n){
  const era = eras.find(e => e.n === n.era) || eras[0];
  document.getElementById('p-era').innerHTML =
    `<b>${escape_(era.title)}</b> · era ${era.n} of 8`;
  document.getElementById('p-title').textContent = n.en;
  document.getElementById('p-ar').textContent = n.ar || '';

  let h = `<p class="p-note">${escape_(n.note)}</p>`;

  if(n.chain && n.chain.length){
    h += `<div class="sect"><div class="sect-h">Descent</div><div class="chain">` +
      n.chain.map(c => `<span>${escape_(c)}</span>`).join('<span style="border:0;background:none">›</span>') +
      `</div></div>`;
  }

  if(n.quran.length){
    h += `<div class="sect"><div class="sect-h">Qur'an</div>`;
    n.quran.forEach(q => {
      h += `<div class="cite"><div class="ref"><span>Surah ${q.surah} · ${escape_(q.surah_roman)} · ayah ${q.ayah}</span></div>
        <div class="q-ar">${escape_(q.ar)}</div><div class="q-en">${escape_(q.en)}</div></div>`;
    });
    h += `</div>`;
  }

  if(n.hadith.length){
    h += `<div class="sect"><div class="sect-h">Hadith</div>`;
    n.hadith.forEach(x => {
      h += `<div class="cite"><div class="ref"><span>${escape_(x.name)} · no. ${x.number}</span>
        <span class="grade">${escape_(x.grade || '')}</span></div>`;
      if(x.text_ar) h += `<div class="h-ar" dir="rtl">${escape_(x.text_ar)}</div>`;
      if(x.text_en) h += `<div class="h-en">${escape_(x.text_en)}</div>`;
      h += `</div>`;
    });
    h += `</div>`;
  }

  const kids = (n.children || []).map(id => byId.get(id)).filter(Boolean);
  if(kids.length){
    h += `<div class="sect"><div class="sect-h">Branches beneath</div><div class="kids">` +
      kids.map(k => `<button data-goto="${k.id}"><span>${escape_(k.en)}</span><span class="k-ar">${escape_(k.ar || '')}</span></button>`).join('') +
      `</div></div>`;
  }

  document.getElementById('p-body').innerHTML = h;
  document.getElementById('p-body').querySelectorAll('[data-goto]').forEach(b => {
    b.addEventListener('click', () => {
      const target = b.dataset.goto;
      const t = byId.get(target);
      if(t && t.parent && t.parent.startsWith('era') && !state.open.has(t.parent)) state.open.add(t.parent);
      layout(); render(); select(target);
    });
  });
}

document.getElementById('p-prev').addEventListener('click', () => step(-1));
document.getElementById('p-next').addEventListener('click', () => step(1));
let seq = [];
function sequence(){
  seq = [];
  const walk = (n) => {
    if(n.kind === 'figure') seq.push(n.id);
    (n.children || []).forEach(id => walk(byId.get(id)));
  };
  walk(root);
}
function step(dir){
  if(!seq.length) sequence();
  const i = seq.indexOf(state.selected);
  const next = seq[(i + dir + seq.length) % seq.length];
  const nd = byId.get(next);
  if(nd && nd.parent && nd.parent.startsWith('era') && !state.open.has(nd.parent)){
    state.open.add(nd.parent); layout(); render();
  }
  select(next);
}

/* ---------------------------------------------------------------- rail + tooltip */
function markRail(){
  document.querySelectorAll('.rail .item').forEach(b => {
    const id = b.dataset.era;
    b.classList.toggle('active', state.open.has(id));
  });
}
function buildRail(){
  const rail = document.getElementById('rail');
  rail.innerHTML = '<div class="ln"></div>';
  eras.filter(e => e.n > 0).forEach(e => {
    const b = document.createElement('button');
    b.className = 'item'; b.dataset.era = e.id;
    b.style.setProperty('--e', ERA_COLOR[e.n]);
    b.innerHTML = `<span class="dot"></span><span class="lbl">${e.title}</span>`;
    b.addEventListener('click', () => {
      if(!state.open.has(e.id)) state.open.add(e.id); else state.open.delete(e.id);
      layout(); render(); fit(); markRail();
      showTip(e, b);
    });
    b.addEventListener('mouseenter', () => showTip(e, b));
    b.addEventListener('mouseleave', hideTip);
    rail.appendChild(b);
  });
}
const tip = document.getElementById('tip');
function showTip(e, anchor){
  tip.innerHTML = `<div class="s">Era ${e.n} · ${e.span}</div><div class="t">${escape_(e.title)}</div>` +
    `<div class="a">${escape_(e.ar)}</div><div class="n">${escape_(e.note)}</div>`;
  const r = anchor.getBoundingClientRect();
  tip.classList.add('on');
  const tw = Math.min(330, window.innerWidth - 24);
  tip.style.width = tw + 'px';
  tip.style.left = Math.min(window.innerWidth - tw - 12, r.right + 12) + 'px';
  tip.style.top = Math.max(12, Math.min(window.innerHeight - tip.offsetHeight - 12,
    r.top + r.height / 2 - tip.offsetHeight / 2)) + 'px';
}
function hideTip(){ tip.classList.remove('on'); }

/* ---------------------------------------------------------------- search */
const q = document.getElementById('q');
const results = document.getElementById('results');
let hits = [], hitIndex = -1;
function runSearch(){
  const term = q.value.trim().toLowerCase();
  if(!term){ results.classList.remove('open'); hits = []; return; }
  hits = nodes.filter(n => n.kind === 'figure' &&
    (n.en.toLowerCase().includes(term) || n.note.toLowerCase().includes(term) ||
     n.ar.includes(q.value.trim()) || (n.short || '').toLowerCase().includes(term))).slice(0, 24);
  results.innerHTML = hits.map((n, i) => {
    const era = eras.find(e => e.n === n.era) || eras[0];
    return `<button data-i="${i}" class="${i === hitIndex ? 'sel' : ''}">
      <div>${escape_(n.en)}</div><div class="r-era">${escape_(era.title)}</div></button>`;
  }).join('') || `<button disabled>Nothing found</button>`;
  results.classList.add('open');
  results.querySelectorAll('[data-i]').forEach(b => b.addEventListener('click', () => {
    goTo(hits[Number(b.dataset.i)]);
  }));
}
function goTo(n){
  if(!n) return;
  results.classList.remove('open');
  q.blur();
  const eraId = n.era ? 'era' + n.era : null;
  if(eraId && !state.open.has(eraId)) state.open.add(eraId);
  layout(); render(); markRail();
  select(n.id);
}
q.addEventListener('input', () => { hitIndex = -1; runSearch(); });
q.addEventListener('keydown', e => {
  if(e.key === 'Enter'){ goTo(hits[Math.max(0, hitIndex)] || hits[0]); }
  if(e.key === 'ArrowDown' || e.key === 'ArrowUp'){
    e.preventDefault();
    hitIndex = Math.max(0, Math.min(hits.length - 1, hitIndex + (e.key === 'ArrowDown' ? 1 : -1)));
    runSearch();
  }
  if(e.key === 'Escape') results.classList.remove('open');
});

/* ---------------------------------------------------------------- pulse */
let pulseTimer = null, lightTimer = null;
function startPulse(){
  stopPulse();
  if(!state.pulse) return;
  sequence();
  const run = () => {
    let i = 0;
    const tick = () => {
      if(!state.pulse) return;
      const id = seq[i % seq.length];
      const g = gNodes.querySelector(`[data-id="${id}"]`);
      if(g){
        g.classList.add('lit');
        setTimeout(() => g.classList.remove('lit'), 2200);
      }
      i++;
      if(i % seq.length === 0){
        lightTimer = setTimeout(run, 1500);
      } else {
        lightTimer = setTimeout(tick, 46);
      }
    };
    tick();
  };
  run();
}
function stopPulse(){
  clearTimeout(pulseTimer); clearTimeout(lightTimer); pulseTimer = lightTimer = null;
  gNodes.querySelectorAll('.node.lit').forEach(g => g.classList.remove('lit'));
}

/* ---------------------------------------------------------------- controls */
document.getElementById('zin').addEventListener('click', () => zoomAt(1.25, innerWidth / 2, innerHeight / 2));
document.getElementById('zout').addEventListener('click', () => zoomAt(0.8, innerWidth / 2, innerHeight / 2));
document.getElementById('zfit').addEventListener('click', () => fit());
document.getElementById('pulse').addEventListener('click', e => {
  state.pulse = !state.pulse;
  e.currentTarget.classList.toggle('on', state.pulse);
  e.currentTarget.setAttribute('aria-pressed', String(state.pulse));
  if(state.pulse) startPulse(); else stopPulse();
});
document.addEventListener('keydown', e => {
  if(e.target.tagName === 'INPUT') return;
  if(e.key === 'Escape') closePanel();
  if(e.key === '+' || e.key === '=') zoomAt(1.2, innerWidth / 2, innerHeight / 2);
  if(e.key === '-' || e.key === '_') zoomAt(0.83, innerWidth / 2, innerHeight / 2);
  if(e.key === '0') fit();
});
window.addEventListener('resize', () => { fit(); });

/* ---------------------------------------------------------------- boot */
function boot(){
  buildRail();
  layout(); render(); markRail();
  fit();
  document.getElementById('stats').textContent =
    `${nodes.filter(n => n.kind === 'figure').length} entries · ` +
    `${nodes.reduce((a, n) => a + n.quran.length, 0)} verses · ` +
    `${nodes.reduce((a, n) => a + n.hadith.length, 0)} hadith references`;
  if(window.matchMedia('(prefers-reduced-motion: reduce)').matches){
    state.pulse = false;
    document.getElementById('pulse').classList.remove('on');
    document.getElementById('pulse').setAttribute('aria-pressed', 'false');
  } else {
    setTimeout(startPulse, 900);
  }
}
document.getElementById('enter').addEventListener('click', () => {
  document.getElementById('intro').classList.add('gone');
  setTimeout(() => document.getElementById('hint').classList.add('gone'), 7000);
  fit();
});
boot();
</script>
</body>
</html>
"""


def main():
    nodes, root_id = build_nodes()
    eras = era_groups(nodes, root_id)
    payload = {
        "nodes": nodes,
        "eras": eras,
        "root": root_id,
        "generated": "build_tree.py",
    }
    blob = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    page = HTML_TEMPLATE.replace("__DATA__", blob)

    out = os.path.join(HERE, "index.html")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(page)

    lineage_path, lineage_count = write_lineage(nodes)
    verses = sum(len(n["quran"]) for n in nodes)
    hadiths = sum(len(n["hadith"]) for n in nodes)
    unresolved = [h for n in nodes for h in n["hadith"] if not h["resolved"]]
    print(f"Wrote {out} ({len(page)/1024:.0f} KB)")
    print(f"  {len([n for n in nodes if n['kind'] == 'figure'])} entries, "
          f"{verses} verses, {hadiths} hadith references")
    print(f"Wrote {lineage_path} ({lineage_count} lineage rows)")
    if unresolved:
        print(f"  note: {len(unresolved)} hadith references kept their supplied "
              "text because the local edition has no such number:")
        for h in unresolved[:10]:
            print(f"    {h['name']} {h['cited_as']}")


if __name__ == "__main__":
    main()
