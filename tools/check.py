#!/usr/bin/env python3
"""Check a breakdown before showing it. PASS / FAIL per line; exit 1 on any FAIL.

  check.py <slug>

Checks only what exists: breakdown.json always; recipe.json and script.md when present.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import APP  # noqa: E402
from notes import ROOT  # noqa: E402

SKILLS = {"tiktok-hook-video", "video-generation-promo", "youtube-tutorial-make-videos-with-ai",
          "step-by-step-tutorial", "blueprint-promo", "new-shop-opening-video", "reverse-engineering-video", "none yet"}
fails = 0


def say(ok, msg):
    global fails
    fails += not ok
    print(("PASS  " if ok else "FAIL  ") + msg)


def toks(s):
    return re.findall(r"[a-z0-9']+", s.lower())


def shared_run(text, source_runs, n=6):
    t = toks(text)
    for i in range(len(t) - n + 1):
        if " ".join(t[i:i + n]) in source_runs:
            return " ".join(t[i:i + n])
    return None


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    d = ROOT / sys.argv[1]
    facts = json.loads((d / "facts.json").read_text())
    b = json.loads((d / "breakdown.json").read_text())
    dur = facts["format"]["duration"]
    beats = b.get("beats", [])

    say(bool(b.get("one_line")), "one_line says what the video is")
    h = b.get("hook", {})
    say(all(h.get(k) for k in ("type", "picture", "words", "text", "why_it_works")),
        "hook has type, picture, words, text, why_it_works (write 'none' for a part that is not there)")
    say(len(beats) >= 2, f"{len(beats)} beats")
    ordered = all(x["start"] < x["end"] for x in beats) and all(beats[i]["end"] <= beats[i + 1]["start"] + 0.05 for i in range(len(beats) - 1))
    say(ordered, "beats are in order and do not overlap")
    if beats:
        holes = [(beats[i]["end"], beats[i + 1]["start"]) for i in range(len(beats) - 1) if beats[i + 1]["start"] - beats[i]["end"] > 1.0]
        say(beats[0]["start"] <= 0.5 and beats[-1]["end"] >= dur - 1.0 and not holes,
            f"beats cover the whole video 0 - {dur} s" + (f" (holes: {holes})" if holes else ""))
        say(all(x.get("role") and x.get("show") and x.get("edit") is not None for x in beats), "every beat has role, show and edit")
        missing = [f for x in beats for f in x.get("frames", []) if not (d / "frames" / f).exists()]
        say(not missing and all(x.get("frames") for x in beats), "every beat points at frames that exist" + (f" (missing {missing[:3]})" if missing else ""))
        lost = [s["n"] for s in facts["shots"] if not any(x["start"] < s["end"] and x["end"] > s["start"] for x in beats)]
        say(not lost, "every shot falls inside a beat" + (f" (shots {lost[:8]})" if lost else ""))
    mv = b.get("signature_moves", [])
    say(5 <= len(mv) <= 8 and all(x.get("move") and x.get("evidence") and x.get("how_we_do_it") for x in mv),
        f"{len(mv)} signature moves (5-8), each with evidence and how_we_do_it")
    say(all(re.search(r"\d", x.get("evidence", "")) for x in mv), "every move's evidence names a time or a frame")
    cr = b.get("craft", [])
    say(len(cr) >= 6 and all(x.get(k) for x in cr for k in ("term", "area", "plain", "seen", "why", "how_we_make_it")),
        f"{len(cr)} craft terms (6 or more), each with term, area, plain, seen, why, how_we_make_it")
    say(len({x.get("area") for x in cr}) >= 3 and all(re.search(r"\d", x.get("seen", "")) for x in cr),
        "craft terms cover 3+ areas (edit / camera / motion / look / sound) and each names a time or frame")
    for key in ("captions", "sound", "cta"):
        say(bool(b.get(key)), f"{key} described")
    say("loops" in b, "open loops listed (an empty list is fine if there are none)")
    for key in ("studied", "lessons", "unsure"):
        say(key in b and (key == "unsure" or len(b[key]) >= 3), f"study notes: {key}" + ("" if key == "unsure" else " (3 or more)"))
    say(len(b.get("method_notes", [])) >= 1, "method_notes: at least one thing to do better next time (feeds the skill's LESSONS.md)")
    proc = json.loads((d / "process.json").read_text()) if (d / "process.json").exists() else []
    steps = {r["step"] for r in proc}
    say({"fetch", "measure"} <= steps and len(steps - {"fetch", "measure", "report"}) >= 1,
        "process log has fetch, measure and at least one note of Claude's own (notes.py)")
    meta = facts["source"].get("meta", {})
    stated = {k: v for k, v in (b.get("numbers") or {}).items()}
    say(all(meta.get(k) == v for k, v in stated.items()), "numbers match the download's own info (nothing guessed)")

    # what the source says: whisper phrases + the corrected lines in the breakdown
    src_text = " ".join(p["text"] for p in facts["speech"].get("phrases", [])) + " " + " ".join(
        f"{x.get('say', '')} . {x.get('text', '')}" for x in beats)
    st = toks(src_text)
    runs = {" ".join(st[i:i + 6]) for i in range(len(st) - 5)}

    rp = d / "recipe.json"
    if rp.exists():
        r = json.loads(rp.read_text())
        share = sum(x.get("share", 0) for x in r.get("beats", []))
        say(0.97 <= share <= 1.03, f"recipe beat shares add up to 1 (now {share:.2f})")
        say(r.get("build_with") in SKILLS, f"recipe build_with is one of our skills ({r.get('build_with')})")
        say(bool(r.get("name") and r.get("fits") and r.get("pacing") and r.get("moves") and r.get("do_not_copy")),
            "recipe has name, fits, pacing, moves, do_not_copy")
        hit = shared_run(json.dumps(r, ensure_ascii=False), runs)
        say(not hit, "recipe carries none of the source's wording" + (f' (found: "{hit}")' if hit else ""))
    sp = d / "script.md"
    if sp.exists():
        hit = shared_run(sp.read_text(), runs)
        say(not hit, "script shares no 6-word run with the source" + (f' (found: "{hit}")' if hit else ""))
    # every saved example must be in the owner's style list
    import subprocess
    sp = Path(__file__).resolve().parents[2] / "video-styles/styles.py"
    if sp.exists():
        out = subprocess.run([sys.executable, str(sp), "check"], capture_output=True, text=True)
        say(out.returncode == 0, "video styles list is complete (video-styles/styles.py check)" + ("" if out.returncode == 0 else ": " + out.stdout.strip()[:300]))
    # the finished rebuild must fit WhatsApp (owner, 2026-12-23)
    bp = d / "breakdown.json"
    rb = json.loads(bp.read_text()).get("rebuilt") if bp.exists() else None
    import re as _re
    for v in dict.fromkeys(_re.findall(r"[^\s,;()]+\.mp4", rb if isinstance(rb, str) else "")):
        rf = next((q for q in (Path(v), d / v, APP / v) if q.is_file()), None)
        if rf is None:
            say(False, f"finished video not found: {v}")
            continue
        mb = rf.stat().st_size / 1e6
        say(mb < 32, f"{rf.name} fits WhatsApp ({mb:.1f} MB, limit 32)" + ("" if mb < 32 else ": run create-short-video/whatsapp.py on it"))
    mp = Path(__file__).resolve().parents[2] / "create-short-video/menu.py"
    if mp.exists():
        out = subprocess.run([sys.executable, str(mp), "check"], capture_output=True, text=True)
        say(out.returncode == 0, "every style is in the /create-short-video pop-up" + ("" if out.returncode == 0 else ": " + out.stdout.strip()[:300]))
    # what was learned must be on GitHub too (owner, 2026-12-27)
    pp = Path(__file__).resolve().parents[1] / "publish/publish.py"
    if pp.exists():
        out = subprocess.run([sys.executable, str(pp), "--status"], capture_output=True, text=True)
        say(out.returncode == 0, "lessons are on GitHub" + ("" if out.returncode == 0 else ": " + (out.stdout + out.stderr).strip()[-300:]))
    print("\n" + ("ALL PASS" if not fails else f"{fails} FAIL"))
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
