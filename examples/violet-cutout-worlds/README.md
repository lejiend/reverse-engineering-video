# Violet talking video with cut-out worlds ("New setup", 2026-12-27)
A plain talking clip, relit in violet, with a thin line plus one huge condensed word per phrase, and cut-out scenes on the nouns.
1. Copy this folder to `<slug>/rebuild/`; put `sound.py` in `sound/`. Speech times come from the `tiktok-hook-video` `--analyze` step.
2. Frames: colour to `footage/c/%04d.jpg`, `tools/person_matte <video> 0 <end>` to `footage/m/%04d.png`, then `cut.py` (`footage/p`).
3. `assets.json` lists the objects; `assets.py` makes them with ChatGPT through Codex (descriptions only, never the speaker's face).
   Ask for lit, mid-tone clothes and hair: black areas come back see-through. Check every cut-out on a green page; `solid.py` fills two of them.
4. In `scene.html`: `SH` = framing of the speaker, `SP` / `WD` = speaker and scene times, `G` = words with their times, `OB` / `PPL` = objects.
5. `node render.mjs still 2.2,5.6 work/s_%.jpg`, look, then `./build.sh` (6 parts at once, about 25 s for 30 s of video).
The speaker's head is never altered: the reference put a brain in the speaker's head, ours shows objects instead.
6. Self-promo copy: `./promo.sh` puts the plain clip (Before) beside the finished film (After) on a light page with the link pill; words and link are in `promo.mjs`.
