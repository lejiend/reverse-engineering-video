#!/usr/bin/env python3
"""Measure a video: shots, pacing, key frames, loudness and silences.

Needs ffmpeg and ffprobe on PATH. Uses only the Python standard library.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path


def run(cmd):
    result = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    if result.returncode != 0:
        sys.exit(f"{cmd[0]} failed:\n{result.stderr[-1500:]}")
    return result


def probe(video):
    out = run(["ffprobe", "-v", "error", "-show_format", "-show_streams",
               "-of", "json", str(video)]).stdout
    data = json.loads(out)
    streams = data.get("streams", [])
    pic = next((s for s in streams if s.get("codec_type") == "video"
                and not s.get("disposition", {}).get("attached_pic")), None)
    if pic is None:
        sys.exit("No video stream found in this file.")
    duration = float(pic.get("duration") or data["format"].get("duration") or 0)
    if duration <= 0:
        sys.exit("Could not read the video's duration.")
    num, _, den = pic.get("avg_frame_rate", "0/1").partition("/")
    fps = float(num) / float(den or 1) if float(den or 1) else 0.0
    width, height = pic["width"], pic["height"]
    rotation = next((d["rotation"] for d in pic.get("side_data_list", [])
                     if "rotation" in d), 0)
    if abs(int(rotation)) % 180 == 90:
        width, height = height, width
    return {"duration": round(duration, 3), "width": width, "height": height,
            "fps": round(fps, 3),
            "has_audio": any(s.get("codec_type") == "audio" for s in streams)}


def find_shots(video, duration, threshold, min_shot):
    log = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(video), "-an",
               "-vf", f"select='gt(scene,{threshold})',showinfo",
               "-f", "null", "-"]).stderr
    bounds = [0.0]
    for match in re.finditer(r"pts_time:\s*([\d.]+)", log):
        cut = float(match.group(1))
        if cut - bounds[-1] >= min_shot and duration - cut >= min_shot:
            bounds.append(cut)
    bounds.append(duration)
    return [{"shot": i + 1, "start": round(a, 3), "end": round(b, 3),
             "length": round(b - a, 3)}
            for i, (a, b) in enumerate(zip(bounds, bounds[1:]))]


def grab(video, when, target):
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(when, 0):.3f}",
         "-i", str(video), "-frames:v", "1",
         "-vf", "scale='min(960,iw)':-2", "-q:v", "3", str(target)])
    return target.exists()


def measure_audio(video, out):
    run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-vn",
         "-ac", "1", "-ar", "16000", str(out / "audio.wav")])
    log = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(video), "-vn",
               "-af", "silencedetect=noise=-35dB:d=0.4,ebur128",
               "-f", "null", "-"]).stderr
    loudness = re.findall(r"I:\s*(-?[\d.]+) LUFS", log)
    starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", log)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    silences = [{"start": round(max(s, 0), 3),
                 "end": round(ends[i], 3) if i < len(ends) else None}
                for i, s in enumerate(starts)]
    return {"integrated_lufs": float(loudness[-1]) if loudness else None,
            "silences": silences}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("--out", type=Path, default=Path("analysis"))
    parser.add_argument("--threshold", type=float, default=0.3,
                        help="cut sensitivity, 0-1; lower finds more cuts")
    parser.add_argument("--min-shot", type=float, default=0.2,
                        help="shortest shot to keep, in seconds")
    args = parser.parse_args()

    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            sys.exit(f"{tool} is not installed or not on PATH.")
    if not args.video.is_file():
        sys.exit(f"File not found: {args.video}")
    if not 0 < args.threshold < 1:
        sys.exit("--threshold must be between 0 and 1.")

    video = args.video.resolve()
    frames, hook = args.out / "frames", args.out / "hook"
    for folder in (frames, hook):
        folder.mkdir(parents=True, exist_ok=True)
        for old in folder.glob("*.jpg"):  # results of an earlier run
            old.unlink()

    info = probe(video)
    duration = info["duration"]
    shots = find_shots(video, duration, args.threshold, args.min_shot)
    edge = 2 / info["fps"] if info["fps"] else 0.08

    for shot in shots:
        a, b = shot["start"], shot["end"]
        shot["frames"] = []
        for label, when in (("a_start", min(a + edge, (a + b) / 2)),
                            ("b_middle", (a + b) / 2),
                            ("c_end", max(b - 2 * edge, (a + b) / 2))):
            target = frames / f"shot_{shot['shot']:03d}_{label}.jpg"
            if grab(video, when, target):
                shot["frames"].append(f"frames/{target.name}")

    for i in range(6):
        if i * 0.5 < duration - edge:
            grab(video, i * 0.5, hook / f"hook_{i * 0.5:.1f}s.jpg")

    lengths = [s["length"] for s in shots]
    report = {
        "file": video.name, **info,
        "settings": {"threshold": args.threshold, "min_shot": args.min_shot},
        "pacing": {"shots": len(shots),
                   "average_shot": round(sum(lengths) / len(lengths), 2),
                   "shortest_shot": min(lengths), "longest_shot": max(lengths),
                   "cuts_in_first_3s": sum(0 < s["start"] < 3 for s in shots)},
        "audio": measure_audio(video, args.out) if info["has_audio"] else None,
        "shots": shots,
    }
    (args.out / "report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"{len(shots)} shots in {duration:.1f}s. Report: {args.out / 'report.json'}")


if __name__ == "__main__":
    main()
