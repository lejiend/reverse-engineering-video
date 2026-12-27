# Study notes: SQL hook (our own): SQL before Python and AI

- Source: output/tiktok-hook-video/sql-hook-take-10/sql-hook-9x16.mp4
- By: not known
- Format: 1080x1920 (9:16 vertical), 32.4 s
- What it is: A 32 s talking-head hook: one question to the viewer, a ranked answer, one reason, then a follow ask. Every picture is drawn from the words being said, in a code-editor window above or beside the speaker.

## The process (what was done, in order)

| When | Step | What was done |
|---|---|---|
| 2026-12-17 21:36 | fetch | local file used in place: output/tiktok-hook-video/sql-hook-take-10/sql-hook-9x16.mp4 |
| 2026-12-17 21:36 | measure | 1080x1920 29.97 fps 32.4 s; 1 shots (ffmpeg scdet), 6 soft picture changes (frame difference), 65 words (whisper base, auto language, starts snapped to the sound), loudness (ebur128), 7 hook frames + 18 shot frames |
| 2026-12-17 21:37 | look | Read sheet.jpg (hook strip) and sheet_shots.jpg (25 frames); read on-screen text and caption style from the frames; checked each of the 6 soft changes against its frame |
| 2026-12-17 21:37 | breakdown | Wrote breakdown.json: 7 beats, 3 open loops, 6 signature moves; spoken lines corrected from the captions in the frames; times compared with the hook's own beat sheet |
| 2026-12-17 21:37 | recipe | Wrote recipe.json with the topic removed (7 roles with shares, pacing targets); build with tiktok-hook-video |
| 2026-12-17 21:37 | report | REPORT.html, BREAKDOWN.md, STUDY.md written; LIBRARY.md updated |

## Craft terms met in this video

- **Kinetic typography** (motion): Text that is animated as the main visual. Seen: 0.3-2.5 s headline types out (h_0000500, h_0001500)
- **Type-on** (motion): Text appearing letter by letter like typing. Seen: 3.1 s query (c_0003300), 22.5 s second query (f_0022880)
- **Layout change (2.5D glide)** (camera): The frame is rearranged smoothly: the speaker shrinks and the stage grows. Seen: 3.0 s and 25.0 s (c_0003300, c_0025330)
- **Pop-in with stagger** (motion): Items grow in one after another. Seen: chips at 5.9, 6.6, 7.1 s (c_0006470)
- **Jump cut** (edit): A cut inside the same shot to remove a pause. Seen: 16.35 s (c_0016650), hidden by a scene change
- **Word-by-word captions** (motion): Subtitles shown two or three words at a time with the spoken word highlighted. Seen: whole video, e.g. h_0001000
- **SFX tied to motion** (sound): Short sounds on things that move: typing clicks and whooshes. Seen: whoosh near 3.0 s (sound starts before the voice at 3.1 s)

## What we studied

- Our own published SQL hook, chosen as the first test because its beat sheet is known, so the measurements could be checked against the truth
- The first 3 s frame by frame (7 frames, every 0.5 s): what is on screen before and during the first sentence
- Where the picture really changes: 0 hard cuts, 6 soft changes found by frame difference, each one looked at in its frame
- Speech timing: 65 words, 13 phrases, starts snapped to the sound; compared with the beat times in the hook's own beat sheet
- Sound: loudness per second and the level between words
- Structure: which sentence does which job, and how long each job gets

## What we learned (to use in our own videos)

- Hard-cut counting says nothing about this style: it has 0 cuts but the picture changes on almost every phrase. Soft changes and frames are the real evidence.
- The hook is 3 s, the answer arrives by 6 s. Nothing is held back for long; the second loop (why?) carries the middle.
- Half the video (8-16 s nuance) uses no new scene. Changing labels on a picture the viewer already understands is cheaper to make and easier to follow.
- The ask comes at about three quarters, after the payoff, and gets its own layout and its own animation.
- Measured phrase starts were within about 0.1-0.25 s of the known beat times once snapped to the sound; raw whisper times were off by up to 0.4 s.

## Not sure / could not measure

- Whether the quiet bed is music or room tone: the level alone cannot tell
- Whisper spelling for Manglish was poor (data analyst became 'datang analogis'); the lines here were corrected from the captions visible in the frames
- No view or like numbers: this was read from a local file, so performance is not part of this study

## Where it went next

- Recipe: `recipe.json` (Question, ranked answer, one reason, follow, build with tiktok-hook-video)
- Script for our version: not written yet
- Rebuilt video: not made yet
