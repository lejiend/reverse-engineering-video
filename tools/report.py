#!/usr/bin/env python3
"""Step 4: turn the breakdown into pages to read.

  report.py <slug>

Reads facts.json, breakdown.json, process.json (and recipe.json / script.md when they exist). Writes:
  REPORT.html    the breakdown with frames (self-contained, opens anywhere)
  BREAKDOWN.md   the same in text
  STUDY.md       the study notes: the process, what was studied, what we learned, what is unsure
  ../LIBRARY.md  one entry per video studied (rebuilt from every folder)
"""
import base64
import html
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from notes import ROOT, log  # noqa: E402

E = html.escape


def ts(t):
    return f"{int(t // 60)}:{t % 60:04.1f}"


def img(d, name, w=150):
    p = d / "frames" / name
    if not p.exists():
        return ""
    return f'<img style="width:{w}px" src="data:image/jpeg;base64,{base64.b64encode(p.read_bytes()).decode()}" title="{E(name)}">'


def load(p, default=None):
    return json.loads(p.read_text()) if p.exists() else default


def bullets(items):
    return "\n".join(f"- {x}" for x in items) if items else "- (none written)"


def study_md(slug, facts, b, process, recipe, has_script):
    m, fmt = facts["source"].get("meta", {}), facts["format"]
    L = [f"# Study notes: {b.get('title') or m.get('title') or slug}", "",
         f"- Source: {facts['source'].get('url') or facts['source']['video']}",
         f"- By: {m.get('uploader') or m.get('channel') or 'not known'}",
         f"- Format: {fmt['width']}x{fmt['height']} ({fmt['shape']}), {fmt['duration']} s",
         f"- What it is: {b.get('one_line', '')}", "",
         "## The process (what was done, in order)", "",
         "| When | Step | What was done |", "|---|---|---|"]
    L += [f"| {r['when']} | {r['step']} | {r['detail'].replace('|', '/')} |" for r in process]
    L += ["", "## Craft terms met in this video", "",
          bullets([f"**{x['term']}** ({x.get('area', '')}): {x.get('plain', '')} Seen: {x.get('seen', '')}" for x in b.get("craft", [])]), "",
          "## What we studied", "", bullets(b.get("studied")), "",
          "## What we learned (to use in our own videos)", "", bullets(b.get("lessons")), "",
          "## Not sure / could not measure", "", bullets(b.get("unsure")), "",
          "## Where it went next", "",
          f"- Recipe: {'`recipe.json` (' + recipe.get('name', '') + ', build with ' + recipe.get('build_with', '?') + ')' if recipe else 'not made yet'}",
          f"- Script for our version: {'`script.md`' if has_script else 'not written yet'}",
          f"- Rebuilt video: {b.get('rebuilt') or 'not made yet'}", ""]
    return "\n".join(L)


def breakdown_md(slug, facts, b):
    pic, sp, so, h = facts["picture"], facts["speech"], facts["sound"], b.get("hook", {})
    L = [f"# Breakdown: {b.get('title') or slug}", "", b.get("one_line", ""), "",
         "## Measured", "",
         f"- {facts['format']['duration']} s, {facts['format']['width']}x{facts['format']['height']}, {facts['format']['fps']} fps",
         f"- {pic['shots']} shots, {pic['cuts_per_10s']} cuts per 10 s, median shot {pic['shot_len_median']} s, "
         f"{len(pic.get('soft_changes', []))} soft picture changes",
         f"- {sp.get('words', 0)} words, first word at {sp.get('first_word_at')} s, "
         f"{sp.get('words_per_minute_while_talking')} words/min while talking",
         f"- Sound bed: {so.get('music_or_sound_bed', 'no audio')}", "",
         "## Hook", "",
         f"- Type: {h.get('type', '')}", f"- Picture: {h.get('picture', '')}", f"- Words: {h.get('words', '')}",
         f"- Text on screen: {h.get('text', '')}", f"- Why it holds: {h.get('why_it_works', '')}", "",
         "## Beats", "", "| Time | Role | Said | Shown | Text on screen | Edit move |", "|---|---|---|---|---|---|"]
    L += ["| " + " | ".join(str(x).replace("|", "/") for x in
                           (f"{ts(x['start'])}-{ts(x['end'])}", x.get("role", ""), x.get("say", ""), x.get("show", ""),
                            x.get("text", ""), x.get("edit", ""))) + " |" for x in b.get("beats", [])]
    L += ["", "## Open loops", ""] + [f"- {ts(x['opens'])} opens: {x['question']} -> "
                                      f"{'closes ' + ts(x['closes']) if x.get('closes') is not None else 'never closed'}"
                                      for x in b.get("loops", [])]
    for key, title in (("captions", "Captions"), ("sound", "Sound"), ("cta", "Call to action")):
        L += ["", f"## {title}", ""] + [f"- {k}: {v}" for k, v in (b.get(key) or {}).items()]
    L += ["", "## The craft (term: plain meaning)", "", "| Term | Area | In plain words | Where | Why it works | How we make it |", "|---|---|---|---|---|---|"]
    L += ["| " + " | ".join(str(x.get(k, "")).replace("|", "/") for k in ("term", "area", "plain", "seen", "why", "how_we_make_it")) + " |"
          for x in b.get("craft", [])]
    L += ["", "## Signature moves", ""] + [f"{i}. **{x['move']}** ({x.get('evidence', '')}). Ours: {x.get('how_we_do_it', '')}"
                                           for i, x in enumerate(b.get("signature_moves", []), 1)]
    return "\n".join(L) + "\n"


def report_html(slug, d, facts, b, process, recipe):
    pic, sp, so, h, fmt = facts["picture"], facts["speech"], facts["sound"], b.get("hook", {}), facts["format"]
    m = facts["source"].get("meta", {})
    stat = lambda n, l: f'<div class="stat"><b>{E(str(n))}</b><span>{E(l)}</span></div>'  # noqa: E731
    li = lambda items: "".join(f"<li>{E(str(x))}</li>" for x in items or [])  # noqa: E731
    kv = lambda o: "".join(f"<tr><th>{E(k)}</th><td>{E(str(v))}</td></tr>" for k, v in (o or {}).items())  # noqa: E731
    numbers = " · ".join(f"{m[k]:,} {k.split('_')[0]}s" for k in ("view_count", "like_count", "comment_count") if isinstance(m.get(k), int))
    beats = "".join(
        f'<tr><td class="t">{ts(x["start"])}<br>{ts(x["end"])}</td><td><span class="role">{E(x.get("role", ""))}</span></td>'
        f'<td>{"".join(img(d, f) for f in x.get("frames", []))}</td>'
        f'<td><p><i>Said:</i> {E(x.get("say", "") or "(nothing)")}</p><p><i>Shown:</i> {E(x.get("show", ""))}</p>'
        f'<p><i>Text:</i> {E(x.get("text", "") or "(none)")}</p><p><i>Edit:</i> {E(x.get("edit", ""))}</p></td></tr>'
        for x in b.get("beats", []))
    moves = "".join(f'<li><b>{E(x["move"])}</b> <span class="ev">{E(x.get("evidence", ""))}</span><br>'
                    f'Ours: {E(x.get("how_we_do_it", ""))}</li>' for x in b.get("signature_moves", []))
    craft = "".join(f'<tr><td><b>{E(x["term"])}</b><br><span class="ev">{E(x.get("area", ""))}</span></td><td>{E(x.get("plain", ""))}</td>'
                    f'<td>{E(x.get("seen", ""))}</td><td>{E(x.get("why", ""))}</td><td>{E(x.get("how_we_make_it", ""))}</td></tr>'
                    for x in b.get("craft", []))
    loops = "".join(f'<li>{ts(x["opens"])} opens: {E(x["question"])} &rarr; '
                    f'{"closes " + ts(x["closes"]) if x.get("closes") is not None else "never closed"}</li>' for x in b.get("loops", []))
    rec = ""
    if recipe:
        rows = "".join(f'<tr><td>{round(x.get("share", 0) * 100)}%</td><td><span class="role">{E(x.get("role", ""))}</span></td>'
                       f'<td>{E(x.get("does", ""))}</td><td>{E(x.get("picture", ""))}</td></tr>' for x in recipe.get("beats", []))
        rec = (f'<h2>Recipe: {E(recipe.get("name", ""))}</h2><p>{E(recipe.get("fits", ""))} Build with '
               f'<code>{E(recipe.get("build_with", ""))}</code>.</p><table><tr><th>Share</th><th>Role</th><th>What it does</th>'
               f'<th>Picture</th></tr>{rows}</table>')
    proc = "".join(f'<tr><td class="t">{E(r["when"])}</td><td>{E(r["step"])}</td><td>{E(r["detail"])}</td></tr>' for r in process)
    return f"""<!doctype html><meta charset="utf-8"><title>Breakdown: {E(b.get('title') or slug)}</title>
<style>
body{{font:15px/1.5 -apple-system,Inter,sans-serif;color:#16202e;background:#f5f6f8;max-width:1080px;margin:0 auto;padding:32px 24px}}
h1{{font-size:26px;margin:0 0 4px}} h2{{font-size:18px;margin:34px 0 10px;border-bottom:2px solid #d9a441;padding-bottom:4px}}
.sub{{color:#5b6675}} .stats{{display:flex;flex-wrap:wrap;gap:10px;margin:18px 0}}
.stat{{background:#fff;border-radius:10px;padding:10px 14px;min-width:120px}} .stat b{{display:block;font-size:20px}} .stat span{{color:#5b6675;font-size:12px}}
table{{border-collapse:collapse;width:100%;background:#fff;border-radius:10px;overflow:hidden}}
td,th{{padding:8px 10px;border-bottom:1px solid #e8eaee;vertical-align:top;text-align:left}} th{{font-size:12px;color:#5b6675}}
td p{{margin:0 0 4px}} td i{{color:#5b6675;font-style:normal;font-size:12px}} .t{{white-space:nowrap;color:#5b6675;font-variant-numeric:tabular-nums}}
.role{{background:#0f1d33;color:#fff;border-radius:6px;padding:2px 8px;font-size:12px;white-space:nowrap}}
img{{border-radius:6px;margin:0 4px 4px 0;vertical-align:top}} .ev{{color:#5b6675;font-size:13px}} li{{margin-bottom:6px}}
.strip img{{width:138px}} code{{background:#e8eaee;padding:1px 5px;border-radius:4px}}
</style>
<h1>{E(b.get('title') or m.get('title') or slug)}</h1>
<div class="sub">{E(m.get('uploader') or m.get('channel') or '')} {('· ' + E(numbers)) if numbers else ''} · {E(facts['source'].get('url') or Path(facts['source']['video']).name)}</div>
<p>{E(b.get('one_line', ''))}</p>
<div class="stats">{stat(f"{fmt['duration']} s", fmt['shape'])}{stat(pic['shots'], 'shots')}{stat(pic['cuts_per_10s'], 'cuts per 10 s')}
{stat(len(pic.get('soft_changes', [])), 'soft picture changes')}{stat(sp.get('first_word_at', '-'), 'first word (s)')}
{stat(sp.get('words_per_minute_while_talking', '-'), 'words / min')}{stat(so.get('integrated_lufs', '-'), 'loudness (LUFS)')}</div>
<p class="sub">Sound bed: {E(so.get('music_or_sound_bed', 'no audio'))}</p>
<h2>The hook (first {min(3.0, fmt['duration']):.0f} s, a frame every 0.5 s)</h2>
<div class="strip">{"".join(img(d, f, 138) for f in facts['frames']['hook'])}</div>
<table>{kv({'Type': h.get('type', ''), 'Picture': h.get('picture', ''), 'Words': h.get('words', ''), 'Text on screen': h.get('text', ''), 'Why it holds': h.get('why_it_works', '')})}</table>
<h2>Beat by beat</h2><table><tr><th>Time</th><th>Role</th><th>Frames</th><th>What happens</th></tr>{beats}</table>
<h2>Open loops</h2><ul>{loops or '<li>none found</li>'}</ul>
<h2>Captions</h2><table>{kv(b.get('captions'))}</table>
<h2>Sound</h2><table>{kv(b.get('sound'))}</table>
<h2>Call to action</h2><table>{kv(b.get('cta'))}</table>
<h2>The craft: what a motion designer would call it</h2>
<table><tr><th>Term</th><th>In plain words</th><th>Where</th><th>Why it works</th><th>How we make it</th></tr>{craft}</table>
<h2>Signature moves</h2><ol>{moves}</ol>
{rec}
<h2>Study notes</h2>
<h3>What we studied</h3><ul>{li(b.get('studied'))}</ul>
<h3>What we learned</h3><ul>{li(b.get('lessons'))}</ul>
<h3>Not sure / could not measure</h3><ul>{li(b.get('unsure'))}</ul>
<h3>The process</h3><table>{proc}</table>
<p class="sub">Study copy only. We copy the structure and the editing style, never the footage, the words, the music or the face.</p>
"""


def library():
    L = ["# Videos we have reverse-engineered", "",
         "One entry per video: what it is, what we learned, where the notes are. Rebuilt by `report.py`.", ""]
    for d in sorted((p for p in ROOT.iterdir() if (p / "breakdown.json").exists()),
                    key=lambda p: (load(p / "process.json", [{}])[0].get("when", ""), p.name)):
        f, b, r = load(d / "facts.json"), load(d / "breakdown.json"), load(d / "recipe.json")
        m = f["source"].get("meta", {})
        L += [f"## {b.get('title') or d.name}", "",
              f"- Folder: `{d.name}/` ([study notes]({d.name}/STUDY.md), [report]({d.name}/REPORT.html))",
              f"- Source: {f['source'].get('url') or f['source']['video']} ({m.get('uploader') or m.get('channel') or 'creator not known'})",
              f"- Studied on: {load(d / 'process.json', [{}])[0].get('when', '?')[:10]}",
              f"- What it is: {b.get('one_line', '')}",
              f"- Hook: {b.get('hook', {}).get('type', '')}",
              f"- Recipe: {r['name'] + ' -> ' + r.get('build_with', '') if r else 'none yet'}",
              "- Learned:"] + [f"  - {x}" for x in b.get("lessons", [])] + [""]
    (ROOT / "LIBRARY.md").write_text("\n".join(L))


SKILL = Path(__file__).resolve().parents[1]


def sync_skill():
    """The skill learns from every video, automatically (owner, 2026-12-17): each report run rebuilds
    MY_LESSONS.md (LESSONS.md, the lessons shipped with the skill, is never overwritten), copies recipes into recipes/, and adds craft terms that are new to craft-terms.md."""
    import re
    import shutil
    done = sorted((p for p in ROOT.iterdir() if (p / "breakdown.json").exists()),
                  key=lambda p: (load(p / "process.json", [{}])[0].get("when", ""), p.name))
    L = ["# Lessons so far (read this before every new video)", "",
         f"Rebuilt automatically by `tools/report.py` from {len(done)} video(s). Do not edit by hand: change the",
         "video's `breakdown.json` (`method_notes`, `lessons`) and run `report.py` again.", "",
         "## How to analyze better (method)", ""]
    for d in done:
        for x in load(d / "breakdown.json").get("method_notes", []):
            L.append(f"- {x} _({d.name})_")
    L += ["", "## What works in videos", ""]
    for d in done:
        b = load(d / "breakdown.json")
        L += [f"### {b.get('title') or d.name}", ""] + [f"- {x}" for x in b.get("lessons", [])] + [""]
    L += ["## Recipes we have", ""]
    (SKILL / "recipes").mkdir(exist_ok=True)
    for d in done:
        r = load(d / "recipe.json")
        if r:
            shutil.copy(d / "recipe.json", SKILL / "recipes" / f"{d.name}.json")
            L.append(f"- `recipes/{d.name}.json`: **{r.get('name', '')}**. {r.get('fits', '')} Build with `{r.get('build_with', '')}`.")
    (SKILL / "MY_LESSONS.md").write_text("\n".join(L) + "\n")
    ct = SKILL / "references" / "craft-terms.md"
    text = ct.read_text()
    norm = lambda t: re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", t.lower()))  # noqa: E731
    have = [norm(part).strip() for line in text.splitlines() if line.startswith("| ") and not line.startswith("| Term")
            for part in re.split(r"[/(]", line.split("|")[1])]
    short = {h for h in have if len(h) <= 3}      # "Bed": exact match only, or it is added again on every run
    have = [h for h in have if len(h) > 3]
    added = []
    for d in done:
        for x in load(d / "breakdown.json").get("craft", []):
            key = norm(x["term"]).strip()
            if key and key not in short and not any(h in key or key in h for h in have):
                if "## Learned from videos" not in text:
                    text += "\n## Learned from videos\n| Term | Plain meaning | First seen in |\n|---|---|---|\n"
                text += f"| {x['term']} | {x.get('plain', '').replace('|', '/')} | {d.name} |\n"
                (have.append if len(key) > 3 else short.add)(key)
                added.append(x["term"])
    if added:
        ct.write_text(text)
    return added


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    slug = sys.argv[1]
    d = ROOT / slug
    facts, b = load(d / "facts.json"), load(d / "breakdown.json")
    if not facts or not b:
        sys.exit("Need facts.json (measure.py) and breakdown.json (written by Claude) first.")
    recipe = load(d / "recipe.json")
    if not any(r["step"] == "report" for r in load(d / "process.json", [])):
        log(d, "report", "REPORT.html, BREAKDOWN.md, STUDY.md written; LIBRARY.md updated")
    process = load(d / "process.json", [])
    (d / "REPORT.html").write_text(report_html(slug, d, facts, b, process, recipe))
    (d / "BREAKDOWN.md").write_text(breakdown_md(slug, facts, b))
    (d / "STUDY.md").write_text(study_md(slug, facts, b, process, recipe, (d / "script.md").exists()))
    library()
    added = sync_skill()
    print("skill updated: MY_LESSONS.md, recipes/" + (f", new craft terms: {', '.join(added)}" if added else ""))
    for f in ("REPORT.html", "BREAKDOWN.md", "STUDY.md"):
        print(d / f)
    print(ROOT / "LIBRARY.md")


if __name__ == "__main__":
    main()
