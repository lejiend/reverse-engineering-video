# Hero-object brand film: "The accent bar" (33 s, 16:9 + 9:16, 2026-12-23)

One object from the logo (the accent bar on the first E) plays a different part in every word: caret, cross of the t,
the l, underline, the I, a chart column, a server, an apostrophe, the !, a line of light, an underline, then it lands
on the logo. No cuts, no camera footage, 38 spoken words that tell one story (the first 25 s version was a list of words: it felt disconnected). Films in the study folder's `rebuild/`.

The topics in it (AI, Data, Cloud) are only a sample: use three words of your own and redraw the letters the object replaces.

Copy the folder to `<slug>/rebuild/`, then:
1. `script.md`: 10 to 14 short rows joined by but / so / then / because (column "Why it follows"; read the voice alone first). For every row write what the hero object IS in that word.
2. Voice: one take, one prompt, a pause between lines (a line changed later is its own short take: `V2` in `sound.py`). Measure where each line starts and ends, fill `LN` in `sound.py`.
3. `scene.html`: `KEYS()` = the object's parts (`a` to `b` = held, the gap to the next = the move). `WL` = the worlds
   and the circle wipes (time, scene, centre, length). `lay()` / `box()` / `cross()` give the exact place of a letter,
   so the object replaces it to the pixel. `silk()` = the moving colour backgrounds. `push()` = slow push on holds.
   Scenes kept from an older cut run on their own clock (`tC`, `tF`, `tH`...: film time -> scene time), so a new order needs new clocks, not new scenes.
4. `python3 sheet.py 16x9 0,0.6,2 out.jpg` (stills first), fix, then `python3 sound.py`,
   `node render.mjs 16x9 video film-16x9.mp4 work/mix.wav` and the same with `9x16` (one scene file, `P` = vertical).
   A 33 s film at 60 fps renders in well under a minute, so render again freely.
5. `python3 check.py film-16x9.mp4 w` = the full sheet and 20-frames-a-second strips of the hand-offs. Read them.
`node render.mjs 16x9 logotest` compares the redrawn wordmark (`LET`) with the logo file. Reuse `LET` for any crisp logo.
