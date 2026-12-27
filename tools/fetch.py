#!/usr/bin/env python3
"""Step 1: get the reference video.

  fetch.py "<link | file | folder>" [--slug name]

A link is downloaded with yt-dlp into output/reverse-engineering-video/<slug>/source/.
A file is used where it is (not copied); a folder means its newest video.
Writes <slug>/source.json and prints the folder. Never reads browser cookies: a link that
needs a login fails here, and the owner saves the file himself.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import APP  # noqa: E402
ROOT = APP / "output" / "reverse-engineering-video"
YTDLP = shutil.which("yt-dlp") or "/opt/homebrew/bin/yt-dlp"
VIDEO_EXT = {".mp4", ".mov", ".m4v", ".mkv", ".webm"}
KEEP = ["title", "uploader", "channel", "description", "duration", "upload_date", "webpage_url", "extractor_key",
        "view_count", "like_count", "comment_count", "repost_count", "width", "height", "fps", "track", "artist"]


def slugify(s):
    s = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    return s[:60].strip("-") or "video"


def free_slug(slug):
    """A new name if the folder already holds another video."""
    base, n = slug, 2
    while (ROOT / slug / "source.json").exists():
        slug, n = f"{base}-{n}", n + 1
    return slug


def from_link(url, slug):
    if not Path(YTDLP).exists():
        sys.exit("yt-dlp is not installed. Fix: brew install yt-dlp")
    tmp = ROOT / "_incoming"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    r = subprocess.run([YTDLP, "--no-playlist", "--no-progress", "--write-info-json", "--no-write-comments",
                        "-f", "bv*[height<=1080]+ba/b[height<=1080]/b", "--merge-output-format", "mp4",
                        "-o", str(tmp / "video.%(ext)s"), url], capture_output=True, text=True)
    vids = [p for p in tmp.iterdir() if p.suffix.lower() in VIDEO_EXT]
    if r.returncode or not vids:
        print(r.stderr.strip()[-1500:], file=sys.stderr)
        if re.search(r"sign in|log ?in|cookies|private", r.stderr, re.I):
            sys.exit("\nThis site wants a sign-in before it gives the video (YouTube does this from this Mac, "
                     "seen 2026-12-17).\nThis tool never reads browser cookies. Save the video to ~/Movies "
                     "(download it in the app, or screen-record it) and pass the file instead.")
        sys.exit("\nDownload failed. Try: brew upgrade yt-dlp   (sites change often).\n"
                 "If the video needs a login or is private, save it to ~/Movies and pass the file instead.")
    info = json.loads((tmp / "video.info.json").read_text()) if (tmp / "video.info.json").exists() else {}
    meta = {k: info[k] for k in KEEP if info.get(k) not in (None, "")}
    slug = slug or free_slug(slugify(f"{meta.get('uploader') or meta.get('channel') or ''} {meta.get('title') or 'video'}"))
    d = ROOT / slug
    (d / "source").mkdir(parents=True, exist_ok=True)
    dest = d / "source" / ("video" + vids[0].suffix.lower())
    shutil.move(str(vids[0]), dest)
    shutil.rmtree(tmp, ignore_errors=True)
    return d, {"kind": "link", "url": url, "video": str(dest), "meta": meta}


def from_file(path, slug):
    p = Path(path).expanduser()
    if p.is_dir():
        vids = sorted((f for f in p.iterdir() if f.suffix.lower() in VIDEO_EXT), key=lambda f: f.stat().st_mtime)
        if not vids:
            sys.exit(f"No video file in {p}")
        p = vids[-1]
    if not p.is_file():
        sys.exit(f"Not found: {p}")
    d = ROOT / (slug or free_slug(slugify(p.stem)))
    d.mkdir(parents=True, exist_ok=True)
    return d, {"kind": "file", "video": str(p.resolve()), "meta": {"title": p.stem}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("source")
    ap.add_argument("--slug")
    a = ap.parse_args()
    ROOT.mkdir(parents=True, exist_ok=True)
    d, src = (from_link if re.match(r"https?://", a.source) else from_file)(a.source, a.slug)
    (d / "source.json").write_text(json.dumps(src, indent=2, ensure_ascii=False) + "\n")
    sys.path.insert(0, str(Path(__file__).parent))
    from notes import log
    log(d, "fetch", ("downloaded with yt-dlp from " + src["url"]) if src["kind"] == "link"
        else "local file used in place: " + src["video"])
    print(d)
    print(src["video"])


if __name__ == "__main__":
    main()
