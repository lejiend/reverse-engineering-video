---
name: reverse-engineering-video
description: Break a reference video down shot by shot (hook, pacing, camera, captions, motion graphics, sound) and write a plan to remake it in the user's own style. Use when the user shares a video and asks how it was made, wants a shot list, or wants to recreate its style.
---

# Reverse-engineering video

Turn a reference video into two files:

1. `breakdown.md`: what is in the video, with timecodes.
2. `remake-plan.md`: how to make a new video that uses the same techniques.

## Before you start

You need the video as a local file, plus `ffmpeg`, `ffprobe` and Python 3.9 or newer.

If the user gives only a link, ask them for the file. Do not bypass a site's
download restrictions.

Ask at most one question, and only if the answer is missing: **what will the new
video be about?** If the user only wants the breakdown, skip `remake-plan.md`.

## Step 1: Measure

Run the script from this skill's folder:

```bash
python3 scripts/analyze.py path/to/video.mp4 --out analysis
```

It writes:

| File | Contents |
|---|---|
| `analysis/report.json` | Duration, size, fps, shot list, pacing, loudness, silences |
| `analysis/frames/` | Start, middle and end frame of every shot |
| `analysis/hook/` | Two frames per second for the first 3 seconds |
| `analysis/audio.wav` | Mono 16 kHz audio for transcription, if the video has sound |

Cut detection can be wrong. If shots look merged, run again with
`--threshold 0.2`. If fast motion or flashes were counted as cuts, use
`--threshold 0.4`. Soft dissolves are often missed, so check long shots by eye.

## Step 2: Look and listen

View the hook frames first, then the frames of every shot. For a video with more
than 40 shots, view the middle frame of each, then all three frames for shots
where something changes.

Transcribe `audio.wav` if a speech-to-text tool is available. If not, say that
the spoken words were not transcribed. Never invent dialogue.

## Step 3: Write breakdown.md

Follow `templates/breakdown.md`. Cover:

- **Hook (0-3 s):** what is seen, read and heard first, and the question it opens.
- **Structure:** the job of each section, such as hook, problem, proof, payoff, CTA.
- **Shots:** timecode, framing, camera movement, content, on-screen text, transition.
- **Pacing:** average shot length, where it speeds up or slows down.
- **Captions:** position, words per screen, font style, colours, highlight, entrance and exit.
- **Motion graphics:** what moves, from where, for how long, and the easing.
- **Look:** lighting, colour, contrast, background.
- **Sound:** voice, music, effects, silences, and whether cuts land on the beat.
- **How it was probably made:** filmed, screen recording, AI-generated, coded motion graphics, or mixed.

### Evidence rules

- Give a timecode for every claim about a specific moment.
- Mark each finding **Measured** (from `report.json`), **Seen** (from a frame),
  **Heard** (from audio you could actually process) or **Guess**.
- Stills do not show motion directly. Compare the start, middle and end frames,
  and mark easing and exact animation timing as **Guess** unless you extracted
  more frames.
- The tools and software used are nearly always a **Guess**. Say so.
- Do not claim that a technique caused views or sales. A video cannot show that.

To check an animation closely, extract more frames:

```bash
ffmpeg -ss 2.0 -t 1 -i video.mp4 -vf fps=12 analysis/closeup_%02d.jpg
```

## Step 4: Write remake-plan.md

Follow `templates/remake-plan.md`. Take the **techniques**, not the content:
write a new script and use new footage, graphics and music.

Use the user's own style if they gave one. If they did not, use this default
caption and graphics style and tell them it is a default:

- Modern glassmorphism: translucent panel, soft background blur, thin light border.
- Premium but classy: one accent colour, generous spacing, no clutter.
- Animated captions: 3-5 words at a time, a short fade and rise, key word highlighted.
- Text stays readable over the busiest frame and inside the platform's safe area.

Give each new shot its timing, visual, script line, caption, motion and sound.
If shots will be AI-generated, add one self-contained prompt per shot.

## Step 5: Check

- Shot times are continuous and end at the video's duration.
- Every shot in `report.json` is in the breakdown, or you say why it was merged.
- Every guess is labelled.
- The remake does not copy the original's script, logo, characters, music or
  a real person's face or voice.

Then tell the user the three techniques most worth reusing, and what you could
not verify.
