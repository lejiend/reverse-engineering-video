#!/usr/bin/env python3
"""Every picture of the film, made by ChatGPT through the Codex command line (built-in image generation, no API key).
assets.py <name...>: one more try for each name, 3 jobs at once, at most 3 tries a picture. Subjects and the shared style: assets.json.
"refs" = our own finished pictures attached as reference. Every try is kept (assets/tries/<name>-<n>.png) and written to assets/record.json;
assets/<name>.png is the newest try that passed the see-through test."""
import json, re, shutil, subprocess, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
OUT = HERE / "assets"
TRIES = OUT / "tries"
REC = OUT / "record.json"
LOCK = threading.Lock()


def make(name, spec, style):
    rec = json.loads(REC.read_text()) if REC.exists() else {}
    n = len(rec.get(name, [])) + 1
    if n > 3:
        return f"STOP {name}: 3 tries used"
    subject, solid, refs = spec["subject"], spec.get("solid"), [OUT / r for r in spec.get("refs", [])]
    prompt = (f"Use your built-in image generation ($imagegen) to make ONE image and save it in the current folder as {name}.png"
              + ("" if solid else ", keeping its alpha channel") + ". "
              "Do not draw it with code, do not use an API key, do not use any other tools or connectors, do not change any other folder.\n"
              + (spec["ref_note"] + "\n" if refs else "") + f"Subject: {subject}\n{spec.get('style', style)}\nFinish by printing the saved file name and its size.")
    t0, result, size = time.time(), "", None
    with tempfile.TemporaryDirectory() as tmp:
        cmd = ["codex", "exec", *[x for r in refs for x in ("-i", str(r))], "--skip-git-repo-check", "-s", "workspace-write", "-C", tmp, "-"]
        try:
            r = subprocess.run(cmd, input=prompt, capture_output=True, text=True, timeout=900)
            code, log = r.returncode, r.stdout + "\n--- stderr\n" + r.stderr
        except subprocess.TimeoutExpired:
            code, log = None, "no answer in 15 minutes"
        (TRIES / f"{name}-{n}.log").write_text(f"exit {code}\n{log}")
        f = Path(tmp) / f"{name}.png"
        sid = re.search(r"session id: (\S+)", log)
        made = sorted((Path.home() / ".codex/generated_images" / sid[1]).glob("*.png"), key=lambda x: x.stat().st_mtime) if sid else []
        if not f.exists() and made:
            shutil.copy(made[-1], f)
        if not f.exists():
            result = f"FAIL: exit {code}, no picture. {log[-400:]}"
        else:
            shutil.copy(f, TRIES / f"{name}-{n}.png")
            im = Image.open(f)
            size = im.size
            if not solid and (im.mode != "RGBA" or im.getchannel("A").getextrema()[0] > 5):
                result = f"FAIL: exit {code}, background is not see-through ({im.mode})"
            else:
                shutil.copy(f, OUT / f"{name}.png")
                result = f"ok: exit {code}, {im.mode} {im.size[0]}x{im.size[1]}"
    with LOCK:
        rec = json.loads(REC.read_text()) if REC.exists() else {}
        rec.setdefault(name, []).append({"try": n, "result": result, "seconds": round(time.time() - t0), "refs": spec.get("refs", []), "prompt": prompt})
        REC.write_text(json.dumps(rec, indent=1))
    return f"{name} try {n}: {result} ({time.time() - t0:.0f} s)"


if __name__ == "__main__":
    TRIES.mkdir(parents=True, exist_ok=True)
    want = json.loads((HERE / "assets.json").read_text())
    with ThreadPoolExecutor(3) as pool:
        for line in pool.map(lambda n: make(n, want["pictures"][n], want["style"]), sys.argv[1:]):
            print(line, flush=True)
