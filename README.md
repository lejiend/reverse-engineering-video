# reverse-engineering-video

A Claude skill that breaks a video down shot by shot, then writes a plan to remake it in your own style.

Give it a reference video and you get:

- **`breakdown.md`**: hook, structure, shot list, pacing, captions, motion graphics, look and sound, with timecodes.
- **`remake-plan.md`**: a new shot plan with script, captions, motion, sound and optional AI video prompts.

Every finding is labelled as measured, seen, heard or a guess, so you know what to trust.

## Requirements

- Python 3.9 or newer (no extra packages)
- [ffmpeg](https://ffmpeg.org/download.html), which includes ffprobe

On a Mac with Homebrew: `brew install ffmpeg`

## Install in Claude Code

```bash
git clone https://github.com/lejiend/reverse-engineering-video.git ~/.claude/skills/reverse-engineering-video
```

## Use

Start Claude Code in the folder that has your video, then ask:

> Reverse-engineer reference.mp4 and plan a 30-second video about AI for small businesses in the same style.

You can also run only the measuring script:

```bash
python3 ~/.claude/skills/reverse-engineering-video/scripts/analyze.py reference.mp4 --out analysis
```

| Option | Default | Use |
|---|---|---|
| `--out` | `analysis` | Output folder |
| `--threshold` | `0.3` | Lower finds more cuts, higher finds fewer |
| `--min-shot` | `0.2` | Shortest shot to keep, in seconds |

## Limits

- Soft dissolves can be missed, and flashes can be counted as cuts.
- The script does not transcribe speech. It saves `audio.wav` for a transcription tool.
- Which software made a video is usually a guess.

## Use it fairly

Learn from the technique, not the content. Write your own script, and use footage, music, logos, faces and voices you have the right to use.
