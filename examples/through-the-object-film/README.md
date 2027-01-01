# Through the object film: "Through the diamond" (20.6 s, 16:9, 60 fps, 2027-01-02)

The camera falls into a clear stone, and every dive comes out in a new world: a real website page floating over a glossy floor.
No voice. Design follows a studio Reel; words, pictures, pages, sound and code are ours. No cuts except one frame that flips white to black.

Order of work:
1. Real pages first: plain HTML with `site-src/style.css` and `app.js` (hero with plate, title, object, foot; page changes dive through the object). The film shows the pages that exist, so nothing on screen is invented.
2. `layers.mjs` photographs each page as separate layers (background, title, words, side pictures) at 2x. `panes.py` = hand-traced window mask for the dive through a building.
3. `film.js`: the whole film as a function of time. `Pstone` traces light through a cut stone (red, green and blue apart) and shows the next world in its facets;
   `CR` opens the stone facet by facet. `SAY` + `HOT` = the typed request and where the coloured words start, `TC` = seconds per letter.
4. `./still.sh 0,1.2,4.5 3` for stills, `python3 sound.py`, then `caffeinate -i node render.mjs video out.mp4 audio/mix.wav` (frames go straight into ffmpeg, nothing saved on disk).
5. Put the reference above ours, same moments, before the full render.

Lessons
- Studio lights decide the stone: 7 wide dim panels and 19 small ones, all with soft edges, over a grey body tone, with highlights rolled off. Hard bright panels on black
  looked like white paper shapes and failed the blind judges (5.5 of 10).
- Open the stone facet by facet, the flat top first (`rf` uses the facet's tilt): the next world then stands inside the stone. A round hole with a zigzag edge looked like torn paper.
- Windows need a different tint and reflection per pane and darker edges, or they look like flat coloured film.
- The room wall is the page's own scenery, out of focus. A flat gradient looked cheap next to the reference.
- Open on the whole stone, side on and calm. Too close is only noise.
- A longer request still reads: type faster (0.056 s a letter), keep the full line about 1.2 s.
- Check the mix by frequency share against the reference: our first mix was nearly all below 120 Hz and would be silent on a phone.
- Read the next world blurred (`lod`) inside the facets. Sharp, its white title turns into small scribbles that stick to the rim.
- The stone must keep turning while it opens, or the dive feels like a mask wipe.
- Vertical version: `python3 tall.py` writes `film-tall.js` and `render-tall.mjs` from the wide film (same width and timing, more room above and below), then
  `node render-tall.mjs video tall.mp4 audio/mix.wav`. Far better than a wide film between blurred bars.
