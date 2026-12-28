#!/usr/bin/env python3
"""Step 2: measure the video. Facts only, no opinions.

  measure.py <slug>

Reads <slug>/source.json (from fetch.py) and writes, in output/reverse-engineering-video/<slug>/:
  facts.json   format, shots (cuts), speech (phrases, pace, pauses), sound (loudness, music bed)
  words.txt    the same, for reading: shots, phrases with times, every word
  frames/      one frame per shot (s###_<ms>.jpg) + the hook every 0.5 s (h_<ms>.jpg)
  sheet.jpg    hook strip, sheet_shots.jpg = one frame per shot
"""
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import APP, FFMPEG, WHISPER, WHISPER_MODEL, contact_sheet, duration, fmt_ts, has_audio, probe  # noqa: E402

ROOT = APP / "output" / "reverse-engineering-video"
HOOK_S = 3.0          # the first seconds get a frame every 0.5 s
MAX_SHOT_FRAMES = 80
CUT_SCORE = 10.0      # scdet score that counts as a cut
WIN = 0.05
WORD_SHIFT = 0.35     # whisper stamps words about this early (measured in tiktok-hook-video)


def ff(args, **kw):
    return subprocess.run([FFMPEG, "-hide_banner", *map(str, args)], capture_output=True, text=True, **kw)


def fmt_info(src):
    info = probe(src)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    w, h = int(v["width"]), int(v["height"])
    rot = abs(int(float((v.get("side_data_list") or [{}])[0].get("rotation", 0) or 0)))
    if rot in (90, 270):
        w, h = h, w
    num, den = (v.get("avg_frame_rate") or "0/1").split("/")
    fps = round(float(num) / float(den), 2) if float(den) else 0
    shape = "9:16 vertical" if h > w * 1.5 else "16:9 wide" if w > h * 1.5 else "square-ish"
    return info, {"width": w, "height": h, "shape": shape, "fps": fps, "duration": round(duration(info), 2),
                  "has_audio": bool(has_audio(info))}


def cuts(src, dur):
    """Cuts at the video's own frame rate (a 2 fps sample misses fast edits), plus the softer picture changes."""
    err = ff(["-v", "info", "-i", src, "-an", "-vf", f"scale=320:-2,scdet=threshold={CUT_SCORE}", "-f", "null", "-"]).stderr
    found = sorted(((float(t), float(sc)) for sc, t in
                    re.findall(r"lavfi\.scd\.score: ([\d.]+), lavfi\.scd\.time: ([\d.]+)", err)))
    hard = []
    for t, sc in found:
        if 0.15 < t < dur - 0.15 and sc >= CUT_SCORE and (not hard or t - hard[-1]["t"] > 0.2):
            hard.append({"t": round(t, 2), "score": round(sc, 1)})
    return hard


def rapid_cuts(src):
    """Every sudden picture change, frame by frame, for short clips. cuts() ignores anything within 0.2 s of the
    last cut, so a burst of 2 to 5 frame shots is badly undercounted (2026-12-27: 14 shots listed, about 30 real).
    A cut is one frame that changes much more than the frames either side; a wipe spreads over many and is left out."""
    try:
        import cv2
    except ImportError:
        return []
    cap = cv2.VideoCapture(str(src))
    fps, prev, d = cap.get(cv2.CAP_PROP_FPS) or 30, None, [0.0]
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        g = cv2.resize(fr, (135, 135), interpolation=cv2.INTER_AREA).astype("int16")
        if prev is not None:
            d.append(float(abs(g - prev).mean()))
        prev = g
    cap.release()
    d.append(0.0)
    return [round(i / fps, 3) for i in range(1, len(d) - 1) if d[i] > 5 and d[i] > 2 * max(d[i - 1], d[i + 1])]


def activity(src, dur, hard):
    """How much the picture changes, 6 times a second (mean grey difference, 0-255), and the peaks that are
    not hard cuts: candidates for a layout change, a big overlay, a zoom or a jump cut on a small face."""
    try:
        import cv2
    except ImportError:
        return [], []
    cap = cv2.VideoCapture(str(src))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    step, i, prev, pts = max(1, round(fps / 6)), 0, None, []
    while cap.grab():
        if i % step == 0:
            ok, fr = cap.retrieve()
            if ok:
                g = cv2.cvtColor(cv2.resize(fr, (160, 160)), cv2.COLOR_BGR2GRAY).astype("int16")
                if prev is not None:
                    pts.append((i / fps, float(abs(g - prev).mean())))
                prev = g
        i += 1
    cap.release()
    if not pts:
        return [], []
    vals = sorted(v for _, v in pts)
    bar = max(4 * vals[len(vals) // 2], 2.0)
    soft = []
    for k in range(1, len(pts) - 1):
        t, v = pts[k]
        if v >= bar and v >= pts[k - 1][1] and v >= pts[k + 1][1] and 0.3 < t < dur - 0.3 \
                and all(abs(t - h["t"]) > 0.5 for h in hard) and (not soft or t - soft[-1]["t"] > 0.7):
            soft.append({"t": round(t, 2), "size": round(v, 1), "scene_change": v >= 50})   # 50+: the whole picture changed (a fast transition the cut detector missed)
    per_s = {}
    for t, v in pts:
        per_s[int(t)] = max(per_s.get(int(t), 0), v)
    return soft, [round(per_s.get(i, 0), 1) for i in range(int(dur) + 1)]


def envelope(wav):
    """Level in dBFS per 50 ms window."""
    import wave
    import numpy as np
    with wave.open(str(wav)) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float) / 32768
    n = 800
    return [float(20 * np.log10(max(np.sqrt((x[i:i + n] ** 2).mean()), 1e-5))) for i in range(0, len(x) - n, n)]


def voice_runs(env, t0, t1):
    """(threshold, floor, onsets, pauses) between t0 and t1 from the level alone."""
    import numpy as np
    seg = env[int(t0 / WIN):int(t1 / WIN) + 1] or env
    floor, top = float(np.percentile(seg, 5)), float(np.percentile(seg, 90))
    thr = max(floor + 15, top - 16)
    v = [e > thr for e in env]
    onsets = [round(i * WIN, 2) for i in range(2, len(v) - 4)
              if v[i] and not v[i - 1] and not v[i - 2] and sum(v[i:i + 4]) >= 3]
    pauses, i = [], 0
    while i < len(v):
        if not v[i]:
            j = i
            while j < len(v) and not v[j]:
                j += 1
            if (j - i) * WIN >= 0.25 and i * WIN > t0 and j * WIN < t1:
                pauses.append((round(i * WIN, 2), round(j * WIN, 2)))
            i = j
        else:
            i += 1
    return thr, floor, onsets, pauses


def loudness(wav):
    err = ff(["-v", "info", "-i", wav, "-af", "ebur128", "-f", "null", "-"]).stderr
    pts = [(float(t), float(m)) for t, m in re.findall(r"t:\s*([\d.]+)\s+TARGET:.*?M:\s*(-?[\d.]+)", err)]
    integ = re.findall(r"I:\s+(-?[\d.]+) LUFS", err)
    per_s = {}
    for t, m in pts:
        per_s.setdefault(int(t), []).append(max(m, -70.0))
    curve = [round(sum(v) / len(v), 1) for _, v in sorted(per_s.items())]
    return (float(integ[-1]) if integ else None), curve, pts


def silences(wav, noise, d):
    err = ff(["-v", "info", "-i", wav, "-af", f"silencedetect=noise={noise}dB:d={d}", "-f", "null", "-"]).stderr
    a = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", err)]
    b = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    return list(zip(a, b))


def whisper_words(wav):
    res = subprocess.run([str(WHISPER), "-m", str(WHISPER_MODEL), "-f", str(wav), "-l", "auto", "-mc", "0",
                          "-ml", "1", "-sow", "-np"], capture_output=True, text=True).stdout
    return tidy_words(re.findall(r"\[(\d+):(\d+):([\d.]+) --> (\d+):(\d+):([\d.]+)\][ \t]*(.*)", res))


def tidy_words(rows):
    out, skip_to = [], -1
    for i, (h1, m1, s1, h2, m2, s2, w) in enumerate(rows):
        w = w.strip()
        # a sound tag can arrive split over several rows: "(upbeat" "music)" was counted as 2 words (2026-12-29)
        if i > skip_to and w[:1] in ("(", "["):
            end = next((k for k in range(i, min(i + 6, len(rows))) if rows[k][6].strip().rstrip(".,!?")[-1:] in (")", "]")), None)
            if end is not None:
                skip_to = end
        if w and i > skip_to:                                # drop [Music], (applause), (upbeat music)
            a = int(h1) * 3600 + int(m1) * 60 + float(s1)
            b = int(h2) * 3600 + int(m2) * 60 + float(s2)
            out.append([round(a + WORD_SHIFT, 2), round(b + WORD_SHIFT, 2), w])
    return out


def phrases(words, quiet, onsets):
    """Words grouped into phrases: split at sentence ends, at gaps > 0.45 s, and at real pauses in the sound.
    Each phrase start is then moved to the nearest moment the sound actually starts (within 0.5 s)."""
    out, cur = [], []
    for i, (a, b, w) in enumerate(words):
        cur.append((a, b, w))
        nxt = words[i + 1][0] if i + 1 < len(words) else None
        pause = nxt is not None and any(qa >= a - 0.2 and qb <= nxt + 0.3 and qb - qa > 0.25 for qa, qb in quiet)
        if nxt is None or re.search(r"[.!?,]$", w) and len(cur) >= 3 or re.search(r"[.!?]$", w) or nxt - b > 0.45 or pause:
            out.append({"start": cur[0][0], "end": max(cur[-1][1], cur[0][0] + 0.05), "text": " ".join(x[2] for x in cur)})
            cur = []
    for i, p in enumerate(out):
        near = [o for o in onsets if abs(o - p["start"]) <= 0.5 and (i == 0 or o >= out[i - 1]["start"] + 0.2)]
        if near:
            p["start"] = min(near, key=lambda o: abs(o - p["start"]))
            p["snapped"] = True
            if i and out[i - 1]["end"] > p["start"]:
                out[i - 1]["end"] = p["start"]
    return out


def grab(src, t, dest, width=540):
    ff(["-y", "-v", "error", "-ss", f"{max(t, 0):.2f}", "-i", src, "-frames:v", "1", "-vf", f"scale={width}:-2",
        "-q:v", "4", dest])
    return dest.exists()


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    d = ROOT / sys.argv[1]
    src = Path(json.loads((d / "source.json").read_text())["video"])
    if not src.exists():
        sys.exit(f"Video missing: {src}")
    work, frames = d / "work", d / "frames"
    work.mkdir(exist_ok=True)
    frames.mkdir(exist_ok=True)
    for old in frames.glob("*.jpg"):
        old.unlink()

    _, fmt = fmt_info(src)
    dur = fmt["duration"]

    # ---- picture: cuts -> shots ----
    cut_list = cuts(src, dur)
    soft, change = activity(src, dur, cut_list)
    edges = [0.0] + [c["t"] for c in cut_list] + [dur]
    shots = [{"n": i + 1, "start": edges[i], "end": edges[i + 1], "len": round(edges[i + 1] - edges[i], 2)}
             for i in range(len(edges) - 1)]
    lens = sorted(s["len"] for s in shots)
    picture = {"cuts": len(cut_list), "shots": len(shots), "cuts_per_10s": round(len(cut_list) / dur * 10, 2),
               "shot_len_median": lens[len(lens) // 2], "shot_len_min": lens[0], "shot_len_max": lens[-1],
               "first_cut": cut_list[0]["t"] if cut_list else None,
               "soft_changes": soft, "change_per_second": change,
               "note": "cuts = hard picture changes (scdet score >= 10). soft_changes (peaks in picture change) are candidates "
                       "for a layout glide, a big overlay, a zoom or a jump cut on a small face: look at the "
                       "frames around each one before calling it anything. change_per_second = how busy the "
                       "picture is (0 = still)."}

    if dur <= 15:
        rapid = rapid_cuts(src)
        picture["rapid_cuts"] = rapid
        if len(rapid) > len(cut_list) * 1.3:
            print(f"RAPID CUTS: {len(rapid)} sudden changes frame by frame against {len(cut_list)} listed cuts; "
                  "use picture.rapid_cuts in facts.json and look at one frame from each")

    # ---- sound + speech ----
    speech, sound, words = {"words": 0}, {"has_audio": fmt["has_audio"]}, []
    if fmt["has_audio"]:
        wav = work / "audio.wav"
        # first_pts=0 keeps the file's own audio start offset, so word times line up with the picture
        ff(["-y", "-v", "error", "-i", src, "-vn", "-af", "aresample=async=1:first_pts=0", "-ac", "1", "-ar", "16000", wav])
        integ, curve, pts = loudness(wav)
        env = envelope(wav)
        words = [w for w in whisper_words(wav) if w[0] < dur + 0.5]
        t0, t1 = (words[0][0] - 0.5, words[-1][1] + 0.3) if words else (0.0, dur)
        thr, floor, onsets, quiet = voice_runs(env, max(t0, 0), min(t1, dur))
        bed_on = floor > -40      # music under the voice: the level cannot show pauses or word starts
        if bed_on:
            onsets, quiet = [], []
        # music-only audio: whisper invents a word or two (seen 2026-12-17: Korean text on an instrumental)
        span = (words[-1][1] - words[0][0]) if words else 0
        if words and (len(words) < 4 or len(words) / max(dur, 1) < 0.15) and span < dur * 0.2:
            speech_note = f"whisper returned {len(words)} word(s), treated as no speech (music read as text)"
            words = []
        else:
            speech_note = ""
        ph = phrases(words, quiet, onsets)
        if words:
            words[0][0] = ph[0]["start"]
        talk = sum(p["end"] - p["start"] for p in ph)
        gaps = [(a, b) for a, b in quiet if b - a >= 0.6]
        if bed_on:               # fall back to gaps between whisper words (less exact)
            gaps = [(words[i][1], words[i + 1][0]) for i in range(len(words) - 1) if words[i + 1][0] - words[i][1] >= 0.6]
        if not words:
            bed = "no speech found: the sound is music / effects only" if (integ or -70) > -50 else "silent"
        elif floor < -60:
            bed = f"none: between words the sound drops to {floor:.0f} dBFS (silence)"
        elif floor < -40:
            bed = (f"quiet: between words the sound stays at {floor:.0f} dBFS (soft music or room tone; "
                   "a level cannot tell which)")
        else:
            bed = (f"yes, clearly audible: the sound never drops below {floor:.0f} dBFS between words "
                   "(music or constant sound under the voice); pauses cannot be measured through it")
        speech = {"words": len(words), "first_word_at": words[0][0] if words else None,
                  "last_word_at": words[-1][1] if words else None,
                  "words_per_minute_overall": round(len(words) / dur * 60) if dur else 0,
                  "words_per_minute_while_talking": round(len(words) / talk * 60) if talk > 1 else None,
                  "talk_share": round(talk / dur, 2) if dur else 0,
                  "pauses_over_0.6s": [[round(a, 2), round(b, 2)] for a, b in gaps],
                  "longest_pause": round(max((b - a for a, b in gaps), default=0), 2),
                  "phrases": ph, "discarded": speech_note,
                  "note": "whisper base model, language auto: times are good to about 0.3 s, spelling is not "
                          "(fix by ear and context, especially when languages are mixed)."}
        sound = {"has_audio": True, "integrated_lufs": integ, "loudness_per_second": curve,
                 "music_or_sound_bed": bed, "floor_between_words_dbfs": round(floor, 1),
                 "sound_starts": onsets[:200]}

    # ---- frames ----
    hook_frames, t = [], 0.0
    while t <= min(HOOK_S, dur - 0.05) + 1e-6:
        p = frames / f"h_{int(round(t * 1000)):07d}.jpg"
        if grab(src, t, p):
            hook_frames.append((t, p))
        t += 0.5
    long_video = dur > 600
    pick = shots
    if len(shots) > MAX_SHOT_FRAMES:      # long video: every shot in the first 60 s, then an even sample
        head = [s for s in shots if s["start"] < 60]
        rest = [s for s in shots if s["start"] >= 60]
        room = max(MAX_SHOT_FRAMES - len(head), 10)
        pick = head[:MAX_SHOT_FRAMES] + [rest[int(i * len(rest) / room)] for i in range(min(room, len(rest)))]
    shot_frames = []
    for s in pick:
        # a little after the cut so text has landed, but inside the shot; long shots also get a late frame
        for tag, tt in [("", s["start"] + min(0.4, s["len"] / 2))] + ([("b", s["end"] - 0.3)] if s["len"] > 4 else []):
            p = frames / f"s{s['n']:03d}{tag}_{int(round(tt * 1000)):07d}.jpg"
            if grab(src, tt, p):
                shot_frames.append((tt, p))
                s.setdefault("frames", []).append(p.name)
    for x in soft[:24]:                   # a frame just after each soft change
        p = frames / f"c_{int(round((x['t'] + 0.3) * 1000)):07d}.jpg"
        if grab(src, x["t"] + 0.3, p):
            shot_frames.append((x["t"] + 0.3, p))
            x["frame"] = p.name
    shot_frames.sort()
    if not long_video:                    # no stretch longer than 3 s without a frame (long single shots)
        have, fill = [0.0] + [t for t, _ in shot_frames] + [dur], []
        for a, b in zip(have, have[1:]):
            n = int((b - a) // 2.5)
            for k in range(1, n + 1):
                tt = a + (b - a) * k / (n + 1)
                p = frames / f"f_{int(round(tt * 1000)):07d}.jpg"
                if grab(src, tt, p):
                    fill.append((tt, p))
        shot_frames = sorted(shot_frames + fill)
    contact_sheet(hook_frames, d / "sheet.jpg", cols=7)
    contact_sheet(shot_frames, d / "sheet_shots.jpg", cols=6)
    # A fixed-frame or one-take video hides its scene changes from both detectors (seen 2026-12-17:
    # 0 cuts, 2 soft changes, about 24 real scenes). With fewer than one change per 6 s, write full-frame
    # strips at 1 frame per second so the whole video can be read: work/look/strip<N>.jpg, 16 frames each.
    strips = []
    if not long_video and (len(shots) - 1 + len(soft)) < dur / 6:
        look = d / "work" / "look"
        look.mkdir(parents=True, exist_ok=True)
        for k in range(int(dur // 16) + 1):
            out = look / f"strip{k}.jpg"
            subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", str(k * 16), "-t", "16", "-i", str(src), "-vf",
                            "fps=1,scale=270:-2,tile=8x2", "-frames:v", "1", "-q:v", "3", str(out)])
            if out.exists():
                strips.append(str(out))
    picture["strips_1fps"] = len(strips)
    # A clip of 20 s or less is usually dense motion design (seen 2026-12-19: 10 s, two camera pull-outs and
    # several card swaps that the per-shot frames missed). Write full-frame strips at 5 frames per second:
    # work/look/dense<N>.jpg, 12 frames each, tile n = n / 5 seconds.
    # Also up to 45 s when the whole picture changes at least once every 3 s without cuts (seen 2026-12-23:
    # a 20 s product film, 0 cuts and 10 starred soft changes).
    dense = 0
    starred = sum(1 for c in picture["soft_changes"] if c.get("scene_change"))
    if dur <= 20 or (dur <= 45 and starred >= dur / 3):
        look = d / "work" / "look"
        look.mkdir(parents=True, exist_ok=True)
        subprocess.run([FFMPEG, "-y", "-v", "error", "-i", str(src), "-vf",
                        "fps=5,scale=360:-2,tile=6x2:padding=4", "-q:v", "3", str(look / "dense%d.jpg")])
        dense = len(list(look.glob("dense*.jpg")))
        if dense:
            print(f"short clip: read work/look/dense1..{dense}.jpg (5 frames a second, 0.2 s per tile)")
    picture["strips_5fps"] = dense

    facts = {"source": json.loads((d / "source.json").read_text()), "format": fmt, "picture": picture,
             "shots": shots, "speech": speech, "sound": sound,
             "frames": {"hook": [p.name for _, p in hook_frames], "shot_frames": len(shot_frames),
                        "sampled": len(pick) < len(shots), "long_video": long_video}}
    (d / "facts.json").write_text(json.dumps(facts, indent=1, ensure_ascii=False) + "\n")

    L = [f"{src.name}   {fmt['width']}x{fmt['height']} ({fmt['shape']})  {fmt['fps']} fps  {dur:.2f} s", "",
         f"PICTURE  {picture['shots']} shots, {picture['cuts_per_10s']} cuts per 10 s, "
         f"shot length median {picture['shot_len_median']} s (min {picture['shot_len_min']}, max {picture['shot_len_max']})"]
    L += ["  soft changes (look at the frames; * = whole picture changed, treat as a scene change): "
          + " ".join(f"{x['t']}{'*' if x.get('scene_change') else ''}" for x in soft)] if soft else []
    L += [f"  shot {s['n']:3d}  {s['start']:7.2f} - {s['end']:7.2f}  ({s['len']:.2f} s)  {' '.join(s.get('frames', []))}" for s in shots]
    if fmt["has_audio"]:
        L += ["", f"SPEECH  {speech['words']} words, first word at {speech['first_word_at']} s, "
                  f"{speech['words_per_minute_while_talking']} words/min while talking, talk share {speech['talk_share']}",
              "PHRASES (seconds; spelling approximate)"]
        L += [f"  {p['start']:7.2f} - {p['end']:7.2f}   {p['text']}" for p in speech.get("phrases", [])]
        L += ["", "PAUSES over 0.6 s"] + [f"  {a:7.2f} - {b:7.2f}  ({b - a:.2f} s)" for a, b in speech.get("pauses_over_0.6s", [])]
        L += ["", f"SOUND  integrated {sound['integrated_lufs']} LUFS; music / sound bed: {sound['music_or_sound_bed']}",
              "  loudness per second (LUFS): " + " ".join(str(x) for x in sound["loudness_per_second"])]
        L += ["", "WORDS"] + [f"  {a:7.2f}  {w}" for a, _, w in words]
    (d / "words.txt").write_text("\n".join(L) + "\n")
    sys.path.insert(0, str(Path(__file__).parent))
    from notes import log
    log(d, "measure", f"{fmt['width']}x{fmt['height']} {fmt['fps']} fps {dur:.1f} s; {picture['shots']} shots "
        f"(ffmpeg scdet), {len(soft)} soft picture changes (frame difference), {speech['words']} words "
        f"(whisper base, auto language, starts snapped to the sound), loudness (ebur128), "
        f"{len(hook_frames)} hook frames + {len(shot_frames)} shot frames")
    for f in ("facts.json", "words.txt", "sheet.jpg", "sheet_shots.jpg"):
        print(d / f)
    if strips:
        print(f"few detected changes: read the {len(strips)} one-per-second strips in {d / 'work' / 'look'} first")
    print(f"{fmt_ts(dur)}  {picture['shots']} shots  {speech['words']} words  {len(hook_frames) + len(shot_frames)} frames")


if __name__ == "__main__":
    main()
