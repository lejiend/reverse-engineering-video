#!/usr/bin/env python3
"""Violet cut-outs made by ChatGPT through the Codex command line. assets.py [name...]; subjects in assets.json, results in assets/."""
import json, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
AT_ONCE = 4
STYLE = ("Style: photorealistic cinematic cut-out for a dark motion graphics video. Deep black shadows, strong violet (#8A00FF) rim light from the left and a softer "
         "violet rim from behind, cool white key light, high contrast, crisp detail. Palette only black, white, lilac and violet. One subject, centred, filling about "
         "90% of the frame, nothing cropped. Genuinely transparent background with a real alpha channel: no floor, no backdrop, no cast shadow, no haze. "
         "No text, no letters, no numbers, no logo, no watermark.")


def make(name, subject, folder):
    with tempfile.TemporaryDirectory() as tmp:
        prompt = (f"Use your built-in image generation ($imagegen) to make ONE image and save it in the current folder as {name}.png, keeping its alpha channel. "
                  "Do not draw it with code, do not use an API key, do not use any other tools or connectors, do not change any other folder.\n"
                  f"Subject: {subject}\n{STYLE}\nFinish by printing the saved file name and its size.")
        try:
            r = subprocess.run(["codex", "exec", "--skip-git-repo-check", "-s", "workspace-write", "-C", tmp, "-"],
                               input=prompt, capture_output=True, text=True, timeout=900)
        except subprocess.TimeoutExpired:
            return f"FAIL {name}: no answer in 15 minutes"
        f = Path(tmp) / f"{name}.png"
        sid = re.search(r"session id: (\S+)", r.stdout + r.stderr)
        made = sorted((Path.home() / ".codex/generated_images" / sid[1]).glob("*.png"), key=lambda x: x.stat().st_mtime) if sid else []
        if not f.exists() and made:       # made, but not copied to the folder: take it from Codex's own store
            shutil.copy(made[-1], f)
        if not f.exists():
            return f"FAIL {name}: no picture. {(r.stdout + r.stderr)[-300:]}"
        im = Image.open(f)
        if im.mode != "RGBA" or im.getchannel("A").getextrema()[0] > 5:
            shutil.copy(f, folder / f"{name}-not-transparent.png")
            return f"FAIL {name}: background is not see-through (saved as {name}-not-transparent.png)"
        box = im.getchannel("A").point(lambda a: 255 if a > 12 else 0).getbbox()   # trim, so every object shows at the same size
        out = folder / f"{name}.png"
        if out.exists():
            out.rename(folder / f"{name}-old.png")
        im.crop(box).save(out)
        return f"ok   {name} {im.size}"


def main():
    want = json.loads((HERE / "assets.json").read_text())
    folder = HERE / "assets"
    names = sys.argv[1:] or [n for n in want if not (folder / f"{n}.png").exists()]
    with ThreadPoolExecutor(AT_ONCE) as pool:
        for line in pool.map(lambda n: make(n, want[n], folder), names):
            print(line, flush=True)


if __name__ == "__main__":
    main()
