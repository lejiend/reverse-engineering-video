"""Paths and small helpers shared by the tools.

REV_VIDEO_HOME  project folder; work goes to <home>/output/reverse-engineering-video (default: current folder)
WHISPER_MODEL   whisper.cpp model file (default: ~/.cache/whisper/ggml-base.bin)
"""
import json
import os
import shutil
import subprocess
from pathlib import Path

APP = Path(os.environ.get("REV_VIDEO_HOME") or Path.cwd()).expanduser().resolve()
FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"
FFPROBE = shutil.which("ffprobe") or "/opt/homebrew/bin/ffprobe"
WHISPER = shutil.which("whisper-cli") or "/opt/homebrew/bin/whisper-cli"
WHISPER_MODEL = Path(os.environ.get("WHISPER_MODEL") or "~/.cache/whisper/ggml-base.bin").expanduser()


def probe(path):
    res = subprocess.run([FFPROBE, "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path)],
                         capture_output=True, text=True)
    if res.returncode:
        raise RuntimeError(f"ffprobe failed: {res.stderr[-1500:]}")
    return json.loads(res.stdout)


def has_audio(info):
    return any(s.get("codec_type") == "audio" for s in info.get("streams", []))


def duration(info):
    return float(info["format"]["duration"])


def fmt_ts(sec):
    sec = max(0, int(round(sec)))
    h, m, s = sec // 3600, sec % 3600 // 60, sec % 60
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def contact_sheet(frames, dest, cols=5):
    from PIL import Image, ImageDraw
    if not frames:
        return None
    thumbs = [(t, Image.open(p).convert("RGB")) for t, p in frames]
    w = 320
    h = int(thumbs[0][1].height * w / thumbs[0][1].width)
    rows = (len(thumbs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * w, rows * h), "black")
    draw = ImageDraw.Draw(sheet)
    for i, (t, im) in enumerate(thumbs):
        x, y = (i % cols) * w, (i // cols) * h
        sheet.paste(im.resize((w, h)), (x, y))
        draw.rectangle([x, y, x + 62, y + 16], fill="black")
        draw.text((x + 3, y + 2), fmt_ts(t), fill="yellow")
    sheet.save(dest, quality=80)
    return dest
