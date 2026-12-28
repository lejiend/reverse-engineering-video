# Ripple and collect film

18.5 s, square, no voice. One friendly object peeks up with a question, a rippling ring opens a second world, loose tiles fall
into the object, a second ring clears the page for one ask, then the logo. Use it for one offer that holds many things.

1. Write the words first in `copy.js`: a question, the problem, four tile labels, the answer, the name, one ask, one address.
2. Put your own logo in `logo.js` (one drawing function per letter or part).
3. Pictures, all made by ChatGPT through Codex (no API key). `assets.json` has one shared style line and one subject per picture:
   - `python3 assets.py bag-closed`, look at it at full size, ask again until it is right (3 tries at most).
   - `mkdir -p assets/cut`, `python3 clean.py bag-closed hole` (the handle stays open), then the rest: the cut-out bag is attached to them as the reference picture.
   - `python3 assets.py bag-open pencil book tile-1 tile-2 tile-3 tile-4 sparkle front-wave sky` (three at a time; every try is kept
     in `assets/tries/` and written to `assets/record.json`).
   - `python3 cut.py`, then `python3 edges.py edges.jpg bag-closed bag-open tile-1 pencil book`: read them on white, black and magenta.
4. `node render.mjs bag "work/b_%.jpg"` shows the bag opening in six steps; `node render.mjs still 2.5,5.6,8.4,11.7,14.5,18.4 "work/s_%.jpg"`
   shows the film. Look at every frame, then change `TM` (all times) in `scene.html`.
5. Sound: `sound-plan.md` lists every effect and the music with its time, length, prompt, price and what came back. Price your own before anything is made.
   Put the files in `sounds/` (`1-music.mp3`, `2-bag-up.mp3`, `3-ripple-1.mp3`, `4-landings.mp3`, `5-zip.mp3`, `6-ripple-2.mp3`), measure them, set the cut points in
   `sound-mix.py` and run it. `sound.py` is the free version made in code; it is used when there is no `sounds/` folder.
6. `./build.sh film-1x1.mp4`, then `python3 qa.py film-1x1.mp4` and read the sheets in `work/`. `python3 burst.py ref=<frame> ours=<frame>` compares the colour burst
   with a reference by numbers.

How it works: `B` is the background canvas and `G` the things in front; one WebGL pass bends both, draws the ring and fades the
colour negative. The world changes in one frame under the ring. Code draws no object: it places, moves, lights and bends pictures.
The bag is two pictures on one canvas (`align.py` lays the open one over the closed one and cuts it into back and front). Tiles are
drawn between `bagBack` and `bagFront`; while it opens, the front rim travels down between the two states. The zip pull is a third
picture: `align.py` lifts it off both states, fills the place from the bag's other side and prints where it sits and how far it travels;
copy those numbers into `pull()` in `scene.html`. Its outline points in `align.py` fit this bag only: draw your own for another object.

Learned here: ask for solid, opaque, tinted surfaces, because white areas can come back see-through; a cut-out can have crumbs
outside its border that only show on dark; keep words out of the pictures and set labels in code; use plain symbols, never a
company's logo; waiting tiles are drawn before the falling one; fast falls need 20 blur moments; leave each line about 2 s. A part that shows in both
states must be one picture, or it doubles during the change. Hard rays look cheap: the burst is noise averaged along curved lines, and it
leaves by brightness, not by a plain fade. The container fills more than half the width. A small line on a photo gets a wide dark glow that
arrives with the words. Generated music misses exact seconds: cut it on its own beat.
