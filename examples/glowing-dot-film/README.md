# Glowing dot film: "The little dot" (40.6 s, 16:9, 60 fps, 2026-12-27)

One glowing dot carries the whole film: it lights words, writes, places i-dots, splits a bar into pills, rides a curve, types
messages, brings a card to life, and ends as the dot of LEJIEND.link. Design follows a studio Reel; words, voice, sound and code are ours.

Copy the folder to `<slug>/rebuild/`, make `work/`, `voice/`, `music/`, `sfx/`, then:
1. `script.md`: 10 to 12 short lines joined by but / so / then. Decide what the dot does in each line.
2. Voice in one take. Measure word edges from the loudness of the file (time stamps from the voice tool were up to 0.4 s off). Fill `LN` in `sound.py`.
3. `film.js`: `TM` = every time; `SEG` = the dot's path; `CAM` = camera keys; `IM` = landings (rings, springs). `Text`, `Glass`, `Fat` = letters, glass, lines.
4. `python3 sheet.py out.jpg 4 0.8,6,8` for stills, `node render.mjs times` after changing times, then `python3 sound.py`,
   `caffeinate -i node render.mjs video work/silent.mp4`, and add the sound with ffmpeg. Plug in the charger: on battery the render takes about 3 times longer.
5. `python3 compare.py` = reference on top, ours below. Colour is judged there, never alone.

Lessons: dim the light, not the colour (`op` goes into `k` in the cloth shader). Solid 3D objects need `transparent:true` or the card is drawn over them.
Only bright parts bloom, white letters stay clean. `env/studio.png` (made with Codex) is what the glossy objects reflect.
Sound: two music takes of the same prompt, one groove and one with single notes, recut on the 0.6 s grid; the dot's voice is one gong-chime tuned to the score.
