#!/usr/bin/env python3
"""HTTP server for the Qur'an and hadith study app.

No web framework is used on purpose: the whole thing runs on the Python
standard library, so the only requirement is what rag_index.py needs
(scikit-learn and joblib) at build time. Once the index exists the app is
offline and self contained.

Routes
    /                       the search interface
    /tree                   the tree of creation
    /api/search?q=&type=    retrieval
    /api/ask?q=             quoted answer with references
    /api/verse?s=&a=        one ayah with all ten languages and its audio
    /api/stats              what is indexed
    /media/ar/<file>.mp3    Arabic recitation, range requests supported
    /media/en/<file>.mp3    English recitation

Usage: python3 src/rag/server.py [--port 8000] [--host 0.0.0.0]
"""
import argparse
import json
import mimetypes
import os
import re
import sys
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import rag_answer
import rag_config as cfg
import rag_retriever

mimetypes.add_type("audio/mpeg", ".mp3")
mimetypes.add_type("text/html", ".html")

INDEX = os.path.join(cfg.WEB_DIR, "index.html")
TREE = os.path.join(cfg.ROOT, "src", "tree", "index.html")
FONTS_DIR = os.path.join(cfg.ROOT, "assets", "fonts")
MEDIA_DIRS = {"ar": cfg.AUDIO_AR, "en": cfg.AUDIO_EN}
SAFE = re.compile(r"^\d{6}\.mp3$")
SAFE_FONT = re.compile(r"^[A-Za-z0-9_-]+\.ttf$")


class Handler(BaseHTTPRequestHandler):
    server_version = "QuranHadithStudy/1.0"

    def log_message(self, fmt, *args):
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))

    # ---------------------------------------------------------------- helpers
    def send_json(self, payload, status=200):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def send_file(self, path, content_type=None, cache=True):
        if not os.path.exists(path):
            self.send_json({"error": "not found", "path": os.path.basename(path)}, 404)
            return
        size = os.path.getsize(path)
        ctype = content_type or mimetypes.guess_type(path)[0] or "application/octet-stream"
        start, end = 0, size - 1
        rng = self.headers.get("Range")
        partial = False
        if rng and rng.startswith("bytes="):
            try:
                a, b = rng[6:].split("-", 1)
                start = int(a) if a else 0
                end = int(b) if b else size - 1
                end = min(end, size - 1)
                if start > end:
                    raise ValueError
                partial = True
            except ValueError:
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{size}")
                self.end_headers()
                return
        length = end - start + 1
        self.send_response(206 if partial else 200)
        self.send_header("Content-Type", ctype)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(length))
        if partial:
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        if cache:
            self.send_header("Cache-Control", "public, max-age=604800")
        self.end_headers()
        with open(path, "rb") as fh:
            fh.seek(start)
            remaining = length
            while remaining > 0:
                chunk = fh.read(min(65536, remaining))
                if not chunk:
                    break
                self.wfile.write(chunk)
                remaining -= len(chunk)

    # ---------------------------------------------------------------- routes
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        query = urllib.parse.parse_qs(parsed.query)

        try:
            if path in ("/", "/index.html"):
                return self.send_file(INDEX, "text/html; charset=utf-8", cache=False)
            if path in ("/tree", "/tree/"):
                return self.send_file(TREE, "text/html; charset=utf-8", cache=False)

            if path == "/api/stats":
                return self.send_json({
                    "indexed": rag_retriever.stats(),
                    "ready": rag_retriever.ready(),
                    "top_k": cfg.TOP_K,
                })

            if path == "/api/search":
                q = (query.get("q") or [""])[0]
                kind = (query.get("type") or ["all"])[0]
                limit = int((query.get("limit") or [cfg.TOP_K])[0])
                limit = max(1, min(50, limit))
                results = rag_retriever.search(q, kind=kind, limit=limit)
                return self.send_json({"query": q, "type": kind, "results": results})

            if path == "/api/ask":
                q = (query.get("q") or [""])[0]
                return self.send_json(rag_answer.ask(q))

            if path == "/api/verse":
                s = int((query.get("s") or ["1"])[0])
                a = int((query.get("a") or ["1"])[0])
                data = rag_retriever.verse(s, a)
                if not data:
                    return self.send_json({"error": "verse not found"}, 404)
                return self.send_json(data)

            if path.startswith("/media/"):
                _, _, lang, name = path.split("/", 3)
                if lang not in MEDIA_DIRS or not SAFE.match(name):
                    return self.send_json({"error": "bad media path"}, 400)
                return self.send_file(os.path.join(MEDIA_DIRS[lang], name))

            if path.startswith("/fonts/"):
                name = path.rsplit("/", 1)[-1]
                if not SAFE_FONT.match(name):
                    return self.send_json({"error": "bad font path"}, 400)
                return self.send_file(os.path.join(FONTS_DIR, name),
                                      "font/ttf")

            if path == "/favicon.ico":
                return self.send_json({"error": "no icon"}, 404)

            return self.send_json({"error": "unknown route", "path": path}, 404)

        except FileNotFoundError as exc:
            self.send_json({"error": str(exc), "hint": "run: python3 src/rag/rag_index.py"}, 503)
        except Exception as exc:  # noqa: BLE001 - report rather than kill the server
            self.send_json({"error": f"{type(exc).__name__}: {exc}"}, 500)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default=cfg.HOST)
    ap.add_argument("--port", type=int, default=cfg.PORT)
    args = ap.parse_args()

    missing = [k for k, ok in rag_retriever.ready().items() if not ok]
    if missing:
        print(f"warning: index missing for {', '.join(missing)}. "
              "Run python3 src/rag/rag_index.py first.", file=sys.stderr)

    httpd = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"Qur'an and hadith study app on http://{args.host}:{args.port}")
    print(f"  tree: http://{args.host}:{args.port}/tree")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nstopping")


if __name__ == "__main__":
    main()
