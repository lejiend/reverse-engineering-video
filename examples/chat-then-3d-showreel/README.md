# Chat, then a 3D story: "The video is done" (44.8 s, 16:9, 60 fps, no voice, 2026-12-24)

**New film from this style:** `python3 .claude/skills/video-styles/styles.py start chat-showreel <name>`, then in that folder:
1. `bash setup.sh` (copies the finished 3D rooms and objects, takes seconds).
2. Write the chat and the 10 to 13 sentences; show them to the owner. Then change `chat()` (bubble words), the `CAP(...)` lines and `BIG(...)` in `scene.html`.
3. `node render.mjs still 1.6,14.5,24 work/s/%.jpg`, look, then `python3 sound.py`, `node render.mjs video film-16x9.mp4 sound.wav`,
   `python3 check.py film-16x9.mp4 calm`, `python3 .claude/skills/create-short-video/whatsapp.py film-16x9.mp4` (from the project folder).
Render 3D again only when a room, a poster, a screen or the keyboard words change (delete that folder in `seq/`, then the matching line of `long3d.sh`).

**Two cuts.** `scene.html` + `sound.py` = the calm cut to copy: chat, then 13 pictures with one sentence each, about 2.1 s per sentence, 112 bpm.
`scene-v1.html` + `sound-v1.py` = the first cut at the reference's speed (25 shots in 16 s): the owner could not follow the story. Keep it only for a pure showreel.
Calm cut: write the sentences first (`CAP(u,'...')` in `SH`), `at0(n)` = bar n, `CM` = the chat's clock. `bash long3d.sh` renders the slow 3D moves into `seq/<name>L`
(needs `all3d.sh` first for the small objects). `python3 check.py film.mp4 calm` = technical checks. Processor cores as a second Blender worker made it slower.

## First cut and tools

12 s of a staged WhatsApp-style chat makes the viewer wait for an honest opinion. The reply lands, the music opens, and 25 very fast
shots show the work, starting with 3D desk rooms. Use it to show range: services, class results, a year of work.

1. **3D first (slow part).** `node tex.mjs` and `python3 clouds.py` make the pictures on screens, posters and keys. `bash all3d.sh` renders
   every 3D shot with Blender (free app, Cycles on the graphics chip) into `seq/<name>/`, one scene at a time; it skips frames that
   exist, so it can be stopped and started. About 5 to 9 s per room frame on this Mac (close OBS, plug in the charger), about 30 minutes for everything. Rows hidden by the black bars are not rendered (`bar` in `kit.py`). Two scenes at once is not faster: the graphics chip is the limit.
   `t.sh <file.py> <scene> <frames> [percent]` = quick test frames. `b3d/kit.py` = desk, drawers, chairs, screens, shelves, plants, blinds, lamps,
   rugs, arrow. `b3d/rooms.py` = rooms A (white, sunny), B (wood and stone), C (desk close-up). `b3d/props.py` = keys, suitcase, phone, toys...
2. **`scene.html`** = the film as `T(t)`. `B` = the bubbles, `CAM*` = camera keys of the chat, `SH` = the shot list `[start, draw]`. Change words there.
   `node render.mjs still 0.9,13,24.4 work/s/%.jpg` = stills. `BLUR` says which shots get motion blur in 2D (3D shots have their own).
3. **`python3 sound.py`** = music and effects made for these cut times: soft chat bed, one breath, then a 168 bpm groove; effects sit on the picture.
4. `node render.mjs video film.mp4 sound.wav`, then `create-short-video/whatsapp.py film.mp4`.

`tex/` and `seq/` are not in the example folder (they are made by step 1); the first film keeps them in its own `rebuild/`.
`tex/c0..c7.jpg` are stills of our own films for the card stacks: replace them with work that fits the topic.

Learned here: keep the WhatsApp colours and box exactly (owner), everything else is ours. One Blender scene at a time: several at once filled
the memory and the disk. Rooms use Blender's AgX view, toys and products the Standard view. Screens inside a room need low light (0.6).
A word cut off by an object in front must still be readable. White menu text disappears on a mint wall.
An object that passes the lens must start in front of the camera, not around it: the camera inside the chair gave black frames.
