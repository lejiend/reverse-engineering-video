# One-card product film: "Make your own film" (36 s, 16:9, no voice, 2026-12-23)

One rounded card is the prompt box, the button, the status pill and then a video player with our own films.
Use it for any "request, material, wait, result" story: a class, an invoice workflow, a tool.

Quickest start: `/create-short-video` (style `one-card`). By hand: copy the folder, then:
1. `service.json` = all the wording and the three clips (pick moments without subtitles and without a cut inside), then `python3 clips.py`. All three
   are scenes of the one result the note asks for.
   `timing.py` = the pace: scene time to film time. Times in `scene.html` and the effects are scene time; the clips (`CL`) and the bed are film time.
2. `scene.html`: `S` = the card's states (held from `a` to `b`, the gap to the next = the morph). `note()` = what is dropped in. `pill()` = the wait. `player()` = the result. `svc()` = extra offers. `end()` = the ask.
   `FAST` = stretches that get 12 sub-frames of motion blur; add every new fast move there.
3. `python3 sheet.py 16x9 0.4,5,7.5 work/s.jpg` (stills), then `python3 sound.py`
   (after `python3 timing.py`),
   `node render.mjs 16x9 video film-16x9.mp4 work/mix.wav` (about 15 s), `python3 check.py film-16x9.mp4` (whole film + joins).
`LET` = the full wordmark and `tile()` = the E icon as exact shapes. 16:9 only so far.

Between the sample clips: a hard cut on the beat (the chord changes with it), each shot settles a little closer and drifts in, one
bar for the one film. The first version pushed them sideways with blur and the owner called it slop (2026-12-23).

Learned here: the full question must be readable once before typing starts (a close-up cropped it); an effect that starts at a
time must not draw before that time (rings at time 0 left a dot cluster); draw the arriving scene over the leaving one, and
let the leaving text go fully before new text arrives; blend navy to gold in under 0.05 s or it looks grey.
