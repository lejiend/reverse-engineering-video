# reverse-engineering-video

A Claude Code skill that takes a video apart to learn how it was made, then helps you make your own original version in the same style.

**Copy how it is built, never what it is.** Pacing, layout, captions and editing moves are learned. Footage, words, music, logos, faces and voices are not reused.

## How it works

1. **Measure**: cuts, picture changes, speech, loudness and frames.
2. **Breakdown**: hook, beats, signature moves and craft terms, each with a time or frame as proof.
3. **Recipe**: the structure with the topic removed, ready to reuse.
4. **Script**: new words on your own topic.
5. **Rebuild**: your own video, started from one of the examples.

For each video you get `REPORT.html`, `BREAKDOWN.md`, `STUDY.md` and `recipe.json`.

## Install

```bash
git clone https://github.com/lejiend/reverse-engineering-video.git ~/.claude/skills/reverse-engineering-video
```

You need Python 3.9 or newer. The commands below are for a Mac with Homebrew:

```bash
brew install ffmpeg yt-dlp whisper-cpp
python3 -m pip install pillow
```

Speech needs a whisper.cpp model at `~/.cache/whisper/ggml-base.bin` (or set `WHISPER_MODEL` to its path).

Only for rebuilding the examples (Mac, Node.js 18 or newer):

```bash
cd ~/.claude/skills/reverse-engineering-video/fonts && npm install   # fonts
cd <your project folder> && npm install playwright-core && npx playwright-core install chromium-headless-shell
```

## Use

Open Claude Code in your project folder:

```
/reverse-engineering-video <link or file> topic: <your topic>
```

Add `stop at: report`, `recipe` or `script` to stop early. Work is saved in `output/reverse-engineering-video/<name>/`. Set `REV_VIDEO_HOME` to save it in another folder.

Links that need a sign-in fail on purpose. Save the video yourself and give the file.

## What is inside

| Folder | Contents |
|---|---|
| `SKILL.md` | The steps Claude follows |
| `LESSONS.md` | Lessons from the first 17 videos studied |
| `tools/` | Download, measure, notes, report and check |
| `recipes/` | 17 reusable video structures |
| `examples/` | Scene code from finished rebuilds, with placeholder words, colours and logo |
| `references/` | Motion design and editing terms in plain words, the breakdown shape and a script template |
| `scripts/`, `templates/` | A lighter version that needs only ffmpeg and Python |

## Good to know

- The examples are code and notes, not finished projects. Photos, logos, voice recordings, music and generated pictures are not included, so add your own. Every name, address, colour and offer in them is a placeholder.
- `tools/person_matte.swift` cuts out a speaker with Apple Vision (Mac only). Build it with `swiftc -O tools/person_matte.swift -o tools/person_matte`.
- The skill mentions a few other skills that are not in this repo. It still works without them.
- `examples/glowing-dot-film/vendor/` contains three.js (MIT licence, three.js authors).
- Soft dissolves can be missed, and speech in mixed languages needs checking by hand.

Made by [the author of this repository](https://github.com/lejiend/reverse-engineering-video).
