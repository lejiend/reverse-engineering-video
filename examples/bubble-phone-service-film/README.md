# Bubble phone service film

56 s, 16:9 and 9:16 from one scene file, no voice: words and pictures on the beat of one music track. A phone asks a question between soap bubbles, tools
rain down until the page is full, everything stops, one big word answers, then one request goes from typed to done. It ends on a scan page, a chat and a question.
Use it to present a service, class or studio to beginners: "start with one job".

1. Words: `words.py` (one line per sentence, with its first beat); the other texts are in `film/film.js`. Run `python3 words.py`.
2. Pictures, all by ChatGPT through Codex: `assets.json` (one style line, one subject each). Clean them into `assets/cut/`. Hold every dark object over white:
   if it is see-through, `python3 solid.py <name>` lays it over its own colour inside its outline.
3. `cards.py` makes the 16 cards of the rain and the ring: your own films and pictures without words, objects on plain grounds, all pulled to one palette.
   Put your frames in `assets/cards/` and set the crops in `C`.
4. Scan code: put your own rows in `film/qr.js` (the sample does not scan), then read the code back from the finished video.
5. Logo: replace `LET` in `film/film.js` with your own letter shapes.
6. Music: ask for the exact tempo (112) and a quiet opening, save it as `music/track.mp3`. `mix.py` uses the opening again as the break and lets the beat drop on
   the turning word (beat 32).
7. `node film/render.mjs wide still 1.5,3.7,15.3 "work/w_%.jpg"`, look, then `zsh build.sh wide tall`. `qa.py` lays out one picture every half second. A copy
   without music is kept, for a song added inside an app.

How it works: everything is a function of time. `say()` shows words one by one: coloured and blurred first, then dark. Fast moves are drawn as six moments added
together. Every scene change carries one thing across: the logo stays while the world turns dark, the page becomes a screen, the send button fills the picture,
the paper becomes a phone.

Learned here
- Blind judges named the ring of cards first: mixed styles and cropped words looked like somebody else's work. One palette, no words, equal spacing along the
  curve (`ARC`, not equal angles).
- Photographic clouds behind the last logo belonged to another film. The soft lights of the light pages, on dark blue, belong to this one.
- A half circle of text round a code looks broken. Fill the circle.
- Chosen stills hide faults: the half-second sheet showed a line touching its frame and words starting under falling cards.
- Leave a full line about a second on screen after its last word.
- The film was first timed to a voice and then to music. Because all times sit in one file, only that file and the scene beats changed.
