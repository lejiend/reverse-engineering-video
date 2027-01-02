# Lessons so far (read this before every new video)

What the author learned from the first 17 videos. Lessons from your own videos go to `MY_LESSONS.md`,
which `tools/report.py` rebuilds by itself.

## How to analyze better (method)

- A video with 0 hard cuts can still change on every phrase. Read the soft changes and the fill frames, not the cut count. _(question-answer-hook)_
- Whisper base spells mixed-language speech badly. Correct every spoken line from the captions visible in the frames. _(question-answer-hook)_
- Phrase starts snapped to the sound are the times to trust (within about 0.1-0.25 s); raw whisper word times drift up to 0.4 s. _(question-answer-hook)_
- Music-only audio makes whisper invent words (2 Korean words here). The tool now discards them; with no speech, read every word from the frames. _(chat-fakeout-showcase)_
- A camera move inside a shot (the punch-in at about 9 s) is not caught as a soft change. For chat or UI sections, make a 2 frames-per-second strip of the whole section. _(chat-fakeout-showcase)_
- My first hand-made strip was cropped to the top half and hid the replies. Never crop a strip. _(chat-fakeout-showcase)_
- Instagram gave only 540x960. Enough for structure and motion; small text (time stamps) is hard to read. _(chat-fakeout-showcase)_
- Loudness per second showed the story of the music (dip during the wait, full at the cut). Always compare the loudness curve with the beat times. _(chat-fakeout-showcase)_
- After a rebuild, run measure.py on our own file and compare with the source: here the two hard cuts matched exactly (10.83, 14.6 s) and the music dip matched in shape, but ours was 6 LU too quiet (-23.8 vs -17.7 LUFS) until the level was raised. Always compare loudness. _(chat-fakeout-showcase)_
- A site with small text reads poorly on a floating panel. Capture the page at a narrow viewport (1024 px wide, 2x) so the type is larger; a page that ends in a long text list is a weak ending for the scroll. _(chat-fakeout-showcase)_
- A cheap generated music bed was rejected. Use a real track with rights, a bed designed for this film, or no music. A level match with the source (LUFS) says nothing about whether the sound is good. _(chat-fakeout-showcase)_
- With music under a voice, level-based pauses are false (19 fake pauses listed) and phrases split badly. Fixed in measure.py during this video: above a -40 dBFS floor it now uses whisper word gaps only. _(kinetic-explainer)_
- The cut detector missed two full scene changes (9.2 and 12.3 s) that were fast transitions; they showed up as soft changes with very high picture change (over 50). Treat a soft change above about 50 as a scene change. _(kinetic-explainer)_
- Whisper made 5 errors in 122 words, all on key terms (made up, Claude, fake facts, rewriting, niche). On-screen keywords and the post caption fixed every one: always cross-check key terms against the frames and the caption. _(kinetic-explainer)_
- Compared with the chat Reel: this one has no musical dip, its tension comes from pace. Do not assume the loudness curve always tells the story. _(kinetic-explainer)_
- Rebuild self-check: ours has 5 hard cuts like the source and a picture change about every 1.9 s (5 cuts + 24 soft changes in 46.4 s, source 2.4 s), voice at 152 words a minute against the source's 176-181, loudness -16.8 LUFS. Structure matched; pace is slower on purpose. _(kinetic-explainer)_
- For a voiced rebuild, generate or record the voice FIRST, time every word from it (whisper word times minus 0.1 s matched the silences), and only then set the scene times. Whisper on the clean voice also proof-reads the take: pick the take whose transcript has every number and name right. _(kinetic-explainer)_
- Write tool names the way they are spoken for the voice model ('sequel', 'Postgres', numbers as words), and keep the proper spelling on screen. _(kinetic-explainer)_
- We have no rendered 3D backgrounds; brand gradients carried the colour script (one colour each for problem, solution and ask). That is the main visual gap against the source. _(kinetic-explainer)_
- Design is part of what gets reverse-engineered: the first rebuild matched structure and pace but used our own house look and read as a different, flatter video. Write design.json from 16 full-size frames (worlds, type roles, components, depth, motion) BEFORE scene code, then compare reference and ours side by side. _(kinetic-explainer)_
- What carried most of the reference's quality: soft-focus landscape plates under a white haze, a sans + one serif-italic word pairing, square white labels with selection handles reused in every scene, glass cards with a second faint frame behind, and flat dark frames with one large coral gradient. _(kinetic-explainer)_
- Do not copy a crop that hides our own subject: the reference cut its product card at the frame edge as a passing transition, but in ours the card IS the thing being shown, and a viewer read the cut-off word as a mistake. Anything the scene is about must be fully readable on screen; only decoration may bleed off the edge. _(kinetic-explainer)_
- A fixed-frame video hides its scene changes from both detectors: 0 cuts and only 2 soft changes in 46 s, although the stage changes about 24 times. The frame (background, header, captions) keeps moving a little all the time, so the 'unusual change' threshold never trips. measure.py now writes full-frame strips at 1 frame per second (work/look/strip*.jpg) whenever it finds fewer than one change per 6 s: read those first. _(fixed-frame-explainer)_
- When captions are burned in word by word, they are the transcript: every whisper word could be checked against the caption box, and the title labels gave the scene names for free. _(fixed-frame-explainer)_
- Instagram gave only 360x640 this time. Structure, layout and big type are readable; the frame's fine print is not. Say so in 'unsure' instead of guessing. _(fixed-frame-explainer)_
- Check the public counts before calling something a proven format: this one has 4 likes. Study it for craft, and say plainly that performance is unknown. _(fixed-frame-explainer)_
- Look for what never changes as well as what changes: here the fixed frame is the main design idea, and a per-scene reading would have missed it. _(fixed-frame-explainer)_
- Whisper word times ran about 0.24 s ahead of the real voice in the rebuild (found by comparing phrase starts with silencedetect pauses on the take). Captions that highlight word by word need that check: measure the pauses, then shift every cue by the difference (one OFF constant in scene.html). _(fixed-frame-explainer)_
- mix-blend-mode: multiply does nothing for a drawing inside a parent that has a CSS filter (the motion-blur wrapper isolates it), so white paper showed as a box. Turn the white of a generated ink drawing into transparency instead (ffmpeg: gray, negate, alphamerge). _(fixed-frame-explainer)_
- One generated sheet can hold several drawings (cups above, shophouse row below) and be cut apart: one call of four instead of two. _(fixed-frame-explainer)_
- The reference puts its caption box at 70-85% of the height, under where the apps draw their own caption. Ours keeps the whole frame inside y 240-1350, so the bottom 30% is plain paper: a deliberate difference, not a miss. _(fixed-frame-explainer)_
- A hook frame must not be empty: the first check render had a blank stage for 1.2 s because the first card waited for its word. The first element is on screen at frame 0; later ones wait for their words. _(fixed-frame-explainer)_
- Self-measure of our file: 0 cuts (same as the source), about 20 soft picture changes, 136 words a minute against the source's 240 (slower on purpose), -16.1 LUFS. _(fixed-frame-explainer)_
- Whisper base mishears clear words in a cloned-voice take that mixes languages: treat its transcript as a timing source only and let a person judge pronunciation by ear _(fixed-frame-explainer)_
- For a clip under 15 s, read every 0.2 s: the tool's 13 frames missed both pull-outs and the card swaps. measure.py should write 5-per-second full-frame strips by itself for short videos (added in this session). _(talking-head-type-behind)_
- A punch-in with blur was counted as a hard cut (6.23 s). Look at the frames either side of every cut before calling it a new shot. _(talking-head-type-behind)_
- Whisper heard the end of the sentence past the end of the file (last word at 10.35 s in a 9.66 s clip): word times near the end of a cut-off clip are not reliable. _(talking-head-type-behind)_
- Some ffmpeg builds have no drawtext filter, so strips cannot carry time stamps: keep a fixed frame rate and count tiles (tile n = n / fps seconds). _(talking-head-type-behind)_
- Read the post caption before judging the content: here it says the video is a style exercise, which changes what the numbers mean. _(talking-head-type-behind)_
- A recording had a door, a TV and notices behind the speaker. Apple Vision's foreground mask cut the speaker out cleanly from 1,114 frames; the chair had to be rebuilt from a background plate (average of pixels while the speaker is not covering them), keyed by colour, with the clean left side mirrored because the right side sat in front of a dark door. _(talking-head-type-behind)_
- Whisper base with language auto turned mixed-language lines into nonsense; forcing each language on each take separately gave usable words and times. Run both languages on mixed speech. _(talking-head-type-behind)_
- The footage ended at the shins and the speaker's arms reached the frame edge on wide gestures, so the pull-outs stop at 0.8 (the reference goes to about 0.55 and shows the feet). Ask for a wider shot next time. _(talking-head-type-behind)_
- The first generated cutaway (a running track in the sky) was rejected: the sky was right, the subject was not. Ask what the cutaway should show before spending credits when the product is not fixed. _(talking-head-type-behind)_
- Self-check of the final file: 38.4 s, 13.4 MB (2.8 Mbit/s, under WhatsApp's 16 MB), -16.3 LUFS. Read as a 2-per-second sheet; not watched in motion and not heard. _(talking-head-type-behind)_
- A scene with no footage of the speaker (the mascot talking) is an insert in the timeline: INS = [before which piece, seconds]; o() adds it, ft() maps our time back to the footage frame, and the sound gets the same silence spliced in before the mascot's line is mixed on top. _(talking-head-type-behind)_
- A wrong word in a take (an old address) cannot be fixed in the same voice: cut the take before the word and let another voice say the right one. _(talking-head-type-behind)_
- Graphics that must sit BEHIND the speaker but be laid out in screen pixels go inside the footage layer with the inverse of its transform (scale(1/s) translateX(-x), same origin). _(talking-head-type-behind)_
- A mascot's voice id is read from that mascot's newest take, never from an old note: a note named the wrong voice once. _(talking-head-type-behind)_
- Sound study: split the reference's audio into bands (below 120 Hz, 120-400, 400-3k, above 6 kHz) and read each per quarter second. A flat low band = a bed; dips in it = drop-outs before hits; onsets in it = impacts to line up against the cut list. _(talking-head-type-behind)_
- Our effects: work/sfx.py synthesizes impact, riser, swish, shimmer and tick, reuses whoosh / pop / chirp / ding we already own, and places them from the same o() mapping as the picture, so a re-cut moves the sound with it. Effects sit about 10 LU under the voice. _(talking-head-type-behind)_
- Music bed made in code (work/bed.py): sub bass, pad, light drums and a small pluck on a 112 BPM grid, with the gain pulled to zero for 0.28 s before each big cut (the reference's drop-out), softer and brighter under the mascot, then ducked by the voice (sidechain) and set about 15 LU under it. _(talking-head-type-behind)_
- A model-made music track is one flat level from start to end (measured: -12 dB every 4 s). The shaping is ours: work/music_fit.py pulls it to zero 0.28 s before each big cut, lowers it under the mascot, lifts it on the proof moment and stops it cleanly before the last frame; then the voice ducks it. _(talking-head-type-behind)_
- Never stop a render that sits in an '&&' chain by killing only the renderer: the chain went on and encoded the cut-short master over the deliverable. Stop the whole chain, or write to a temporary name and move it into place only after the checks. _(talking-head-type-behind)_
- This 20 s clip changes its whole picture 10 times with 0 cuts, but dense strips were only written for clips up to 15 s. measure.py now also writes them up to 45 s when starred soft changes come at least once every 3 s. _(hero-object-brand-film)_
- Whisper on auto language turned French into 'Prepare' and Japanese into 'Mom's the checker'. For a video that mixes languages, cut it at the language changes and run each part in its own language. _(hero-object-brand-film)_
- Follow one object through the whole film before listing scenes: a scene-by-scene reading would have missed that the ball is the main idea. _(hero-object-brand-film)_
- For films built on transitions, make a 20 frames-per-second strip of every hand-off; at 5 per second most are only one or two tiles. _(hero-object-brand-film)_
- The first cut felt disconnected: the reference moves from word to word by effect alone, but our film needed a story line. Write the lines as one chain joined by but, so, then, because, and read them without the picture before animating. _(hero-object-brand-film)_
- Ask exactly what is offered, and on what terms, before writing a promise line, so the first version is right. _(hero-object-brand-film)_
- Compared with the source, our film is 5 s longer and holds each world a little longer because it carries 23 spoken words, not 12. _(hero-object-brand-film)_
- The logo file had rough edges that only showed on the full-size end card: check brand files at 100% before animating them. _(hero-object-brand-film)_
- Freeze detection found six dead holds that looked fine on contact sheets; a slow push fixed most of them. Run it on every type-led film. _(hero-object-brand-film)_
- The scene change at 4.0 s is as sudden as a cut but was listed only as a small soft change, because both sides are dark. In dark videos check every soft change frame by frame. _(one-card-product-film)_
- The tool's frames had nothing for the button, the pill's middle or the flip. For interface films add one frame per state of the main object before writing the beats. _(one-card-product-film)_
- Six frames per second with time stamps on 640 px tiles was enough to read the interface text; the tool's 360 px dense tiles were not needed after that. _(one-card-product-film)_
- Read the caption first: it says this is a remake, so its design ideas may belong to someone else and we take only the general method. _(one-card-product-film)_
- Rebuild: 16:9 only. Our version keeps the question readable for about 0.7 s before typing, longer than the source's placeholder, because it carries the message. _(one-card-product-film)_
- Feedback on our rebuild: the blurred sideways push between sample clips looked like slop. Replaced by hard cuts on the beat. A transition the reference never used must not be invented as filler; two finished films next to each other need only a cut. _(one-card-product-film)_
- Feedback on the 21 s rebuild: rushed, and the result clips did not match the note in the film. The source's pace fits a product people already know; an offer nobody has seen needs reading time. Now 36 s, and all result scenes come from the one film the note asks for. _(one-card-product-film)_
- The first shot of 12.28 s hides three jumps in framing (2.98, 4.42 and 9.6 s) that the cut detector missed: one moving interface can contain cuts _(chat-then-3d-showreel)_
- A frame strip made with fps=4 can be up to 0.12 s off; use exact times for anything that must match _(chat-then-3d-showreel)_
- Blender with several jobs at once filled memory and the disk: one 3D scene at a time, WebP frames, stop under 2 GB free _(chat-then-3d-showreel)_
- Blender's AgX view makes toy colours dull: use Standard for product objects, AgX for rooms _(chat-then-3d-showreel)_
- Self-check of our version: 25 shots against 23, median shot 0.70 s against 0.75 s, first cut 12.25 s against 12.28 s, -15.0 LUFS against -18.6 _(chat-then-3d-showreel)_
- Check the last frame of every 3D sequence against the cut list: three shots asked for one frame more than was rendered. The two frames at each cut show it at once _(chat-then-3d-showreel)_
- The graphics chip is the limit for Blender: skip rows hidden by black bars, close OBS and plug in the charger; two scenes at once is not faster _(chat-then-3d-showreel)_
- Our first cut copied the speed and shot list and nobody could follow it: test the sentences alone, in order, before any scene is built _(chat-then-3d-showreel)_
- The calm cut uses 13 pictures with one sentence each; it is what the style now means _(chat-then-3d-showreel)_
- measure.py listed 14 shots; a frame-by-frame count gave about 30. It ignores any cut within 0.2 s of the last one. For clips under 15 s, list every frame that changes more than twice as much as its neighbours before writing the beats. _(fixed-mark-logo-wheel)_
- The sound-bed test reads very close hits as a constant bed. Check the level in the longest gap between hits before writing 'music'. _(fixed-mark-logo-wheel)_
- Write the gaps between cuts in frames, not seconds: the slowing pattern shows at once in frames. _(fixed-mark-logo-wheel)_
- Measure the position of anything that seems fixed. Here it showed that the background does all the moving. _(fixed-mark-logo-wheel)_
- Our first rebuild borrowed three pictures too closely (lit key, blurred word list, side menu). Before building, write next to every reference picture what ours shows instead; only the technique may match. _(fixed-mark-logo-wheel)_
- Stills hid two faults that a 10 frames a second strip of the wheel showed at once: a later story picture repeated in the wheel, and a sentence lying on a photo edge. _(fixed-mark-logo-wheel)_
- Two blind rounds. Round 1: both judges doubted ours was studio work. Round 2, after new pictures: both said studio work (about 65 of 100 sure) and technique only. The reference still scored higher on composition, type, colour and light. _(fixed-mark-logo-wheel)_
- Our 20 s version was too fast to understand. In a film that must explain, every picture with words stays 2 s and every story scene 3 to 6 s; the reference's cut speed is not copied. _(fixed-mark-logo-wheel)_
- Too many coded effects sounded cheap: 69 beeps, bells, ticks and typing clicks in 36 s. Use few effects (about one per scene), real recorded-style sounds, each tied to something seen, and no riser or clock ticks. _(fixed-mark-logo-wheel)_
- 0 real cuts: the detector reported 3 shots, but the changes at 5.0 and 26.0 s are fast flashes. Read films like this at 5 fps, then the hand-offs at 20 fps _(glowing-dot-film)_
- The word times that come with an ElevenLabs take were up to 0.4 s off and cut the first sound of one word. Measure word edges from the loudness of the file before slicing _(glowing-dot-film)_
- Judge colour side by side with reference frames from the first still: our first cloth looked fine alone and was clearly too yellow next to it _(glowing-dot-film)_
- A 15.23 s clip misses the automatic dense strips, whose limit is 15 s; made by hand here, the limit is now 20 s. _(violet-cutout-worlds)_
- A picture-in-picture showcase hides cuts: the frame around it never changes, so the detector reported 0 cuts although the After card has seven scene changes. Crop to the inner card first. _(violet-cutout-worlds)_
- ChatGPT cut-outs with black clothes or hair came back see-through (only 10 to 34% solid). Ask for lit mid tones and test each cut-out on a plain green page before building. _(violet-cutout-worlds)_
- Rendering in six parallel parts made a 30 s film in about 25 s, so a full render is cheaper than a long debate over stills. _(violet-cutout-worlds)_
- Putting two finished videos on one page with ffmpeg shifted the violet. Name the colour matrix on every video input (scale in_color_matrix=bt709), overlay in RGB (format=gbrap / gbrp), then measure the card against the full film: the difference was 0.8 to 2.1 of 255 after the fix. _(violet-cutout-worlds)_
- A Before and After promo costs almost nothing once the film exists: one page image, two rounded masks and one ffmpeg command made a 30 s video in about 6 seconds. Offer it with every talking-head rebuild. _(violet-cutout-worlds)_
- Whisper's sound tag '(upbeat music)' came back split over two rows, so measure.py counted 2 spoken words and called the music a bed under a voice. The tag filter now joins a tag that runs over several rows; measured again, the film has 0 words. _(ripple-collect-film)_
- Two of the listed 'shots' here are effects: the swap at 2.0 s is one frame inside a ring that lasts 0.6 s. Describe the effect and the swap separately. _(ripple-collect-film)_
- At a hand-off, check background and foreground apart: at the second ring the sky left at 5.5 s and the folder at 5.67 s, which a 5-per-second strip shows as one change. _(ripple-collect-film)_
- For music without a voice, measure the spacing of the low hits (here 0.47 s): it gives the grid that a rebuild's bed needs. _(ripple-collect-film)_
- measure.py reads loudness from a reduced sound file: it gave -18.0 and -20.0 LUFS where ffmpeg on the full stereo files gave -13.9 and -16.1. Compare two films with the same tool, and set the final level with ffmpeg. _(ripple-collect-film)_
- Self-check of the rebuild: 2 hard cuts and 3 shots, the same as the reference; 4 soft changes against 2, because it is 18.5 s against 8.3 s; 2.2 LU quieter; nothing still for over 0.3 s except the last 1.2 s. _(ripple-collect-film)_
- Things that fall together need a drawing order: the falling item was hidden behind one still waiting. Draw waiting items first, then the falling one, then the front of the container. _(ripple-collect-film)_
- Blur with 8 moments a frame left visible copies on a fast fall; 20 moments were needed there, and 1 is enough everywhere else. _(ripple-collect-film)_
- Check small side pictures against famous logos: a drawn paper plane looked like a messaging app's logo and was replaced. _(ripple-collect-film)_
- Two states of one object (closed and open): make and approve the first, attach it as the picture reference for the second, then lay the second over the first by matching points in the part that did not change. Here 85 points matched, 0.6 px off on average, so nothing jumped. _(ripple-collect-film)_
- A made cut-out can hide faults: crumbs outside its border and an inside that is partly see-through. Look at it on magenta, and look at its colours with the see-through layer ignored. If the colours are intact, a mask makes it solid; if they are gone, ask again with tinted, fully opaque surfaces. _(ripple-collect-film)_
- To open a container made of two pictures, move the front rim down between them, with the inside above it and the closed cloth below it. A soft wipe between the two pictures looks like a smudge. _(ripple-collect-film)_
- Give every prop the first approved object as reference and one shared style line, and keep words out of the pictures: labels set in code are always spelled right. _(ripple-collect-film)_
- Self-check of the version with made pictures: the same 2 cuts, 3 shots and 4 soft changes as the first version, so swapping the art did not change the rhythm; the sound file was reused unchanged. _(ripple-collect-film)_
- When one line of an approved film changes, give that version its own words file. Two versions sharing one file would have changed the older film at its next render. _(ripple-collect-film)_
- A longer label needs time as well as space: two words more in a pill meant starting it a quarter of a second earlier, so it stays sharp for about 1.85 s before the next transition bends it. _(ripple-collect-film)_
- Write the sound plan as a table before pricing: cue, length used, length to ask for, level against the music and one specific prompt per item. Four landings asked for in one recording give natural variation for the price of one item. _(ripple-collect-film)_
- Before updating a skill from a staged copy, compare it with the live files again: two of them had been edited in the meantime, and copying the old folder over them would have erased a new section. _(ripple-collect-film)_
- Compare a colour effect by numbers: share of each colour, amount of fine texture, patch size and hard edges, on the same frame of both films. Our second version had 7% violet where the reference had 30%, which the eye only called 'harsh'. _(ripple-collect-film)_
- Soft hair or fur in a shader: average fine noise along short curved lines, then colour big soft patches with it. Straight rays from the middle always look like hard streaks. _(ripple-collect-film)_
- Let an effect leave by brightness: the bright parts of the new picture come through first. A plain fade shows two pictures on top of each other. _(ripple-collect-film)_
- One moving part, one picture. Two pictures of the same bag each had their own zip pull, so both showed during the change. Lift the part off both, repair the place under it from the object's other side, and move one copy. _(ripple-collect-film)_
- Fix weak text contrast on a photo with a wide soft dark glow behind the line that comes in together with the words; earlier than the words it looks like a smudge. _(ripple-collect-film)_
- A generated music track does not follow exact seconds: the deep part came at 8 s instead of 4 s. Measure the file and cut it on its own beat grid; that needed no second paid take. _(ripple-collect-film)_
- Ask for fewer hits per recording than you think you need: four landings came back as two, each with a bounce, and the bounces were cut out as the missing two. _(ripple-collect-film)_
- Self-check of version 3: 2 cuts and 3 shots like the reference, 5 soft changes against 2, -15.0 LUFS, true peak -2.1 dBFS. _(ripple-collect-film)_
- Before giving words to slots, measure how long each slot is really readable. A counter badge with five steps looked right for five names, but each step lasts 1 to 3 frames; names belong in the slots that hold still. _(chain-of-shapes-interface-film)_
- When the topic changes, ask again what each borrowed object means. The lock was right for a story about access and wrong for one about ability; a switch in the same place and frames kept the measured motion and told the new story. _(chain-of-shapes-interface-film)_
- Choose example numbers from the picture backwards: read the drawn bar on its new scale, then split that value over the rings. Everything then adds up and the rings stay close to the measured ones. _(chain-of-shapes-interface-film)_
- Rebuild a few stills from the measured data before trusting it: laid beside the reference, one still showed at once that a card has its own slide on top of the camera zoom, which the camera fit had hidden (up to about 90 px on its first frames). _(chain-of-shapes-interface-film)_
- The tool reported 0 cuts and 1 shot. There are two real one-frame scene changes (frames 62 and 155); both hide on a carried shape or inside a fast move. In a film made of hand-offs, look for frames where the background colour jumps. _(chain-of-shapes-interface-film)_
- The file says 12.12 s, but the picture has exactly 360 frames (12.0 s); the rest is padding that the sound format adds. Count frames with ffprobe before planning a frame-exact study. _(chain-of-shapes-interface-film)_
- Splitting the film by frame ranges between several readers worked because each border had 8 shared frames and all wrote the same shape of data; decide the data shape first. _(chain-of-shapes-interface-film)_
- Ask for sound times as frames on the beat grid: it showed that the edit was cut to the music, which the loudness curve alone does not show. _(chain-of-shapes-interface-film)_
- Look at a cut-out on a dark background before judging it. A viewer that ignores transparency shows leftover colour under clear pixels as a glow or crumbs; a good icon sheet was rejected for a glow that was not there. _(chain-of-shapes-interface-film)_
- When the compare tool says the whole film is a little darker, test the tool's own reader first with a plain white file at both sizes. The fast shrink from 1080p read white as 253; accurate rounding fixed it. _(chain-of-shapes-interface-film)_
- Joining rendered parts can leave uneven time stamps, so a 30 fps film reads as 30.0016. Round the time stamps when joining and read the frame rate from the finished file. _(chain-of-shapes-interface-film)_
- After a fix, look at the fixed frames in the finished film. One re-rendered part was saved in the wrong folder, the old part was joined again and the score did not change; the same byte count gave it away. _(chain-of-shapes-interface-film)_
- When a borrowed counter gets a new meaning, its bar must mean the same as its words. The bar was copied at two thirds full beside 'last of five'; both blind judges saw it. _(chain-of-shapes-interface-film)_
- A close match also copies the reference's weak points: dim labels, a flat halo and short holds. Tell the owner before the build which ones they get with a 95 % match. _(chain-of-shapes-interface-film)_
- Check that finished sounds can be downloaded before paying for them. Ten paid items were made but the download needed an approval that nobody could give in that run. _(chain-of-shapes-interface-film)_
- Measure a generated sound before planning round it: tempo, onsets, noise floor and where the energy sits. A music track asked for with a beat came back as two struck chords that die away, and a switch click came back as rumble with no click. _(chain-of-shapes-interface-film)_
- Decide each sound by itself: of ten generated files six were used, one was used in part and three were replaced by sounds made in code. A steady tone became a falling one by changing its playing speed along a curve, and two single hits served as many small ones at different speeds. _(chain-of-shapes-interface-film)_
- Rings in a dark gradient come from rounding to whole grey levels, and the encoder keeps them. A still dither in the last picture step plus finer encoder settings softens them; judge it on a brightened frame and by the local mean, never by neighbouring pixels. _(chain-of-shapes-interface-film)_
- Ask the owner which address the ending must show before the build, as its own question. An address that stood in an approved script was still changed after the owner watched the finished film. _(chain-of-shapes-interface-film)_
- The tool counted 3 shots and missed both eased zooms (11.3 and 27.8 s). For a talking head, make a frame-by-frame strip wherever the head size changes between one-per-second frames. _(two-angle-podcast-clip)_
- The wall colour read at 9.1 s was a flash, not the grade: sample a colour at several moments and drop the outlier. _(two-angle-podcast-clip)_
- macOS has no timeout command: a call that starts with it fails at once and nothing runs. _(two-angle-podcast-clip)_
- measure.py found no soft changes and nothing about words behind the head: a two-frames-a-second strip of the whole video showed them at once. Make that strip first for every talking video. _(podcast-clip-stacked-words)_
- The first rebuild copied the caption look from a few stills and missed the movement. Study entry and exit frame by frame before writing any caption code. _(podcast-clip-stacked-words)_
- The centre / side split shows a music bed under a centred voice, where the loudness curve cannot. _(podcast-clip-stacked-words)_
- Lip timing of a generated clip must be compared word by word with the real voice: lay the two sound pictures (spectrograms) under each other. _(podcast-clip-stacked-words)_
- Caption motion: follow the coloured key word by its colour mask on every frame and read the distance left per frame. The first study guessed 0.27 s eases; the real entry has a 17-frame tail, and that tail is what makes it feel like the original. _(podcast-clip-stacked-words)_
- Save every inline step of a build as a tool and run the whole kit in an empty folder before calling it saved: the test found two missing steps, one missing file and a fixed film length. _(podcast-clip-stacked-words)_
- The tool listed a cut at 5.23 s that is only bright facets passing during a dive. The one true hard cut is frame 660 (11.0 s), with a picture change of 207 against 20 to 70 in the dives. Compare the size of the jump before naming a cut. _(through-the-object-film)_
- A film made of dives has high picture change for 20 to 40 frames in a row; a cut is high on one frame. Plot change per frame and read its width. _(through-the-object-film)_
- Reading the low band per quarter second showed two clear drop-outs that the loudness per second only hinted at. _(through-the-object-film)_
- Read the time each line is complete, not the time its first letter appears: the request looks like 1.3 s on screen but is complete for about half a second. _(through-the-object-film)_
- Rebuild: too few, too large studio lights burned the glass stone to white. 7 wide dim panels and 19 tiny bright ones gave clean facets. _(through-the-object-film)_
- Rebuild: put the reference above our frames before the full render. It showed three faults that looked fine alone: opening too close, name too small, rooms in flat colour instead of the page's own scenery. _(through-the-object-film)_
- Rebuild: compare the mix with the reference by share of energy per frequency band. Ours was nearly all below 120 Hz, which a phone cannot play. _(through-the-object-film)_
- Rebuild: when several picture jobs run at once they can mix up their results: look at every file under its name. Trace window masks by hand; choosing by colour broke the bars. _(through-the-object-film)_
- Rebuild, blind judges round one: failed on glass (5.5 against 8.5). Cause: hard bright light panels on black with no grey in between. Fixed with soft-edged panels, a grey body tone and rolled-off highlights. _(through-the-object-film)_
- Rebuild: opening a glass object as a round hole with a jagged edge reads as torn paper. Opening it facet by facet, the flat top first, puts the next scene inside the stone. _(through-the-object-film)_
- Blind judging: give the judges a folder whose path does not name the maker. Two judges knew the sides from the folder name. _(through-the-object-film)_
- Rebuild, blind judges round two: every score 6 or more, glass still 2.5 under the reference. Causes: a sharp title refracted into scribbles, a stone that stood still while opening, even grey facets. Fixed with a blurred read inside the facets, more spin in the dive, deeper blacks and smaller hot lights. _(through-the-object-film)_
- Rebuild, blind judges round three: scores pass. Glass 6.5 against 8 for both judges (5.5 at first), type 8 to 8.5 against 7, studio side only 57 to 58 percent sure. Still weaker than the reference: window panes look flat, the name is not cut from the glass, and the green dive clears in about two frames. _(through-the-object-film)_
- The tool found 3 cuts and 19 soft changes. 17.0 and 32.43 s are true cuts; the one at 34.67 s is a poster turning into a phone, not a cut. _(bright-bubble-service-film)_
- Strips at 3 pictures a second in 6 x 6 sheets made every caption readable in four pictures; the automatic strips were not written for a 47 s film. _(bright-bubble-service-film)_
- Whisper wrote a statement where the typed text shows a question mark; the screen wins. _(bright-bubble-service-film)_
- measure.py gave -17.5 LUFS and ffmpeg -14.2 on the same file, as noted before: set the final level with ffmpeg. _(bright-bubble-service-film)_
- Check free disk space before a study: it was 153 MB at the start. _(bright-bubble-service-film)_
- The voice was dropped halfway: with every word time in one file (words.py) the film moved from voice times to beat times without touching the drawing code. _(bright-bubble-service-film)_
- Music generators ignore a request for a quiet break in the middle. Ask for a quiet opening and use those bars again as the break; cut 10 ms before the beat with a 12 ms crossfade. _(bright-bubble-service-film)_
- The track came back at exactly the tempo asked for (112), so film and music share one grid and only whole bars had to move. _(bright-bubble-service-film)_
- A sheet with one picture every half second found faults the chosen stills missed: a line touching its frame and words that began while cards still covered them. _(bright-bubble-service-film)_
- Dark objects came back see-through from the picture model twice. Laying them over their own solid colour inside the outline was quicker than a third try. _(bright-bubble-service-film)_
- Four blind judges, two rounds: the first round scored our consistency 6.5 against 8.5 and 9; after one palette for all cards, a full circle round the scan code and a clean ending it was 6.5 and 7 against 8. Still open: soap bubbles are too flat, and the gold of the words is browner than the gold of the objects. _(bright-bubble-service-film)_
- Before a sheet of cards made from older films is used, take out every word and pull all of them to one palette. Judges see mixed sources as unrelated clip art. _(bright-bubble-service-film)_

## What works in videos

### Talking-head hook (our own): a common beginner question, answered

- Hard-cut counting says nothing about this style: it has 0 cuts but the picture changes on almost every phrase. Soft changes and frames are the real evidence.
- The hook is 3 s, the answer arrives by 6 s. Nothing is held back for long; the second loop (why?) carries the middle.
- Half the video (8-16 s nuance) uses no new scene. Changing labels on a picture the viewer already understands is cheaper to make and easier to follow.
- The ask comes at about three quarters, after the payoff, and gets its own layout and its own animation.
- Measured phrase starts were within about 0.1-0.25 s of the known beat times once snapped to the sound; raw whisper times were off by up to 0.4 s.

### Chat fake-out, then website reveal

- A video with no voice and no face can hold attention for 29 s if a question is asked on screen in the first 3 s and answered late (here 6.7 s later).
- The wait is the content: 6 of 29 seconds show almost nothing moving. Do not fill a suspense hold with extra animation.
- Three sections, three media: graphics (chat), real footage (bridge), screen recording (showcase). Each change of medium is a pattern interrupt, so only 2 hard cuts are needed.
- A wide screen recording works in 9:16 when it sits on a tilted panel with a glow and reflection, with the text in the empty space below.
- One type lockup repeated three times carries all the words: promise, name of the work, ask. About 20 words in total outside the chat.
- The music level follows the story (dip during the wait, full on the reveal). We can do this with a gain envelope on our generated bed.
- The proof is the real product: the showcase is just the page being scrolled, 14 s, no cuts.

### Kinetic-type explainer with voiceover: the SCRIPT method

- A faceless explainer can run 41 s when the voice never pauses (181 words a minute) and the picture changes every 2.4 s on average.
- Hard cuts are saved for chapter changes (5 of them); inside a chapter everything moves by transition. That is why it feels fast but not choppy.
- Colour does the storytelling: problem in pink, red and dark, solution in purple. Decide the colour script before designing scenes.
- The screen shows keywords, never the full sentence. One to four words per beat is enough when the voice carries the rest.
- The argument is told twice (story, then before/after list) and the ask comes after both, on the emptiest frame of the video.
- A comment-keyword ask produced more comments (7,347) than likes (4,945). It only works if every commenter really gets the reply.
- Structure to reuse: accusation hook, what you do, what it costs, name the fix, how it works, before, after, scope, ask.

### Worked-example explainer in one fixed frame: the missing booking link

- A how-to holds together for 46 s when one made-up business carries every step: problem, fix and result all use the same sentence.
- The problem is told from the customer's side in first person; the fix is told to the business. The switch is what makes it feel like a story.
- A fixed frame with a title label, karaoke captions and a chapter bar lets the stage change about 24 times without confusing anyone, and with 0 hard cuts.
- The on-screen prompt is shorter than the spoken one, and the full prompt is in the post caption: three versions for three reading speeds.
- The ask is 'save this', and the caption makes saving worth it. It asks for nothing we could not deliver.
- This video has 4 likes: we are studying how it is built, not proof that it performs.

### Talking head with words behind the speaker: a 10 s hiring intro

- A plain talking-head take becomes a designed video when the keyword of each phrase is set huge and placed behind the head. That one layer order does most of the work.
- Record on a plain, evenly lit backdrop with space above the head. It makes the cut-out easy and leaves room for the type.
- One locked camera take can give five compositions: scale and move the speaker to where the layout needs her.
- One accent colour for everything that was added. Here nothing red exists in the footage, so every red thing is read as information.
- Put the only cutaway where the message turns (from who I am to what I want), not at random.
- About 3 to 5 words on screen per second of speech is the ceiling here, and only one of them is big.

### One ball that never leaves: a voice product film

- Choose one hero object and give it a job in every scene. That is what lets a film with about ten worlds and 0 cuts feel like one shot.
- Start every transition from the object or the click. A wipe with an origin feels caused; a wipe from the edge of the screen does not.
- Show a feature by changing one thing at a time: same word, new voice, new colour, new typeface.
- About 12 spoken words in 20 s is enough when each word acts out its own meaning.
- Put a breath with no text straight after the loudest moment (12.0-13.2 s) before saying what it means for the viewer.
- End by turning the last thing on screen into the logo instead of cutting to an end card.
- This film has no call to action. Ours needs one if it must bring people somewhere.

### One card that keeps changing: an AI assistant product film

- Tell a whole task with one object: box, button, pill, page. The viewer never has to find the new thing.
- Show request, material, wait and result, in that order. The wait gets its own calm scene (1.7 s) because it builds the question 'what comes back?'.
- Use the accent colour only while something is happening.
- Start on a close-up of the interface and pull out. A full screen of interface at once is too much in a phone feed.
- Do not expect anyone to read a long document on screen. Light up its headings.
- Four of the 14 seconds are only logo. That suits a brand film; a film that must bring people somewhere should give part of that time to an ask.

### A client chat, then the work behind it

- Spend 40% of the film on one simple wait. The fast part feels faster because the chat was slow.
- Let the client's line, not the maker's, introduce the work.
- Copying a camera means measuring it: tracked positions gave a near match on the first try.
- A real 3D room needs few seconds: about two seconds of rooms carry the whole feeling of quality.
- In very fast shots use one object, one to three words and one flat world each.
- Keep the cut grid and compose the music to it, then every hit is already on the picture.

### One mark that never moves: a logo reveal on a slowing wheel

- Keep one thing still and everything else can change as fast as you like.
- A rhythm that slows down is a promise: it makes people wait for the stop.
- Build each picture outwards from the logo, so the logo belongs in it instead of being stuck on top.
- Save the only soft transition and the only deep sound for the reveal.
- The fast part cannot carry words. Anything that must be read needs its own calm picture.
- This film says who, not why. Ours needs a reason and a place to go.

### One glowing dot that never leaves: a motion studio film

- Give the hero object the punctuation: full stop, i-dots, question mark, dot of the address
- Dim the light, not the colour: a dimmed yellow turns olive, a dimmed light stays orange
- A gap in the music costs nothing and makes the next hit big
- Show the grey, dead version first, then the living one with the same layout
- Tune the effect to the music: a gong-chime in the same key is a voice, not a beep

### Before and after: a talking head turned into a violet motion piece

- Relighting the room does more than any graphic: the same take looks like a studio set.
- Leave the face for a built scene only on nouns that can be pictured, then come straight back.
- One big word per phrase, linking words small. The eye reads the big one alone.
- Low hits sit on scene changes, not on every word.
- A finished film is also the raw material for a Before and After.

### Star, sky, folder: a free resource pack in 8 seconds

- One unusual transition used twice is enough to give a short film its own signature.
- Hide the scene change inside the effect: the swap itself is one frame, and the ring is what people remember.
- Show the pack as things that fall into one container, so 'everything in one place' is seen before it is read.
- Hold the low end back until the new world opens; the first deep hit makes the reveal.
- Clear the whole frame before the ask. One line on an empty page cannot be missed.
- The offer, the ask and the post caption all use so few words that one replay covers what was missed.
- The effect can stay fast while the reading time grows: the rings kept the reference's length, and every line of words got about 2 s.
- Hero objects and props come from the image route by default; code moves them. With objects drawn in code the first version looked hand-coded and had to be made again.
- Give the one big colour moment the reference's own mix of colours, measured, not guessed: the share of pink, violet, blue, cyan and white decides whether it feels soft or harsh.
- The container has to look big enough to hold everything: once it filled more than half the width, the promise 'all in one' was easier to see.

### A graph becomes a score, a score becomes controls: a 12 s interface film

- Plan a film as a chain of shapes: write what each thing turns into before writing what it looks like.
- Hide a scene change on the frame where only one bright shape is visible; nobody sees a cut there.
- Put the scene changes on the beat and the small effects between beats: here the four big changes sit within a frame of a beat.
- Take the high sounds out of the music for half a second after the turning point; the quiet makes the moment heavy without a louder hit.
- Give the room one light and let it answer the story: off for the threat, back for the controls, brightest for the name.
- Move the camera all the time, but slow it down to almost nothing whenever something must be read.
- Repeat one entrance for the same kind of thing (dot, pill, icon, number, line, label): the second and third time need no explaining.

### Podcast clip on a burnt-orange wall, two cameras, big words behind the speaker

- Two angles are enough for 31 s when the second one is used once and the main one is re-framed by eased zooms.
- A plain wall with one strong colour makes ordinary footage look designed; the wall needs a lit side and a darker side.
- Save big stacked type for the strong phrases and use one small word at a time between them, so the eye gets a rest.
- An off-camera look turns a statement into something overheard; keep it through the whole clip.
- Start and end on the strongest sentence, with no greeting and no goodbye.

### Podcast clip: two angles, stacked yellow-orange words, some behind the head

- Bring in a caption line as one block with motion blur; word by word looks like a subtitle tool.
- Put about one phrase in four or five on the free wall instead of the chest. Behind the head is the source's way; ask the speaker first, because in our rebuild it was turned down: words stay in front and never cover the face.
- Alternate the key colour between yellow and orange per phrase and vary it per letter.
- Let the old stack whip out while the new one is already coming in.
- Get hands into every generated shot: the speaker's hands carry most of the movement in the long last shot.
- A real room looks real because the light on the wall changes and the wall gives a little of its colour back to dark clothes. Match those two before touching saturation.
- Skin is not one colour: ears and nose redder, forehead golden, beard area cooler, highlights warm white. Small amounts, tracked on every frame, and nothing is reshaped.
- Keep a music bed under a talking voice at about 14 LU. At 11.5 and 9 a speech check misheard key words that were clear without music.

### Through the diamond: a prompt, three web pages, one name (web studio promo)

- Show the next scene inside the object before entering it: the viewer sees where the camera is going, so a very fast change stays easy to follow.
- Repeat one layout and change only the world. The second and third result need about a second each because the eye already knows where everything is.
- Give one small accent shape every job: punctuation, cursor, button and last mark.
- Keep the request to three words, and let the last word be the promise.
- Take the deep sound away while something is being typed and give it back on the result.
- Put one plain, almost empty picture after the richest moment, so the closing words are the only thing to read.
- A flip from white to black on the same drawing is a strong hit that costs no new picture.

### Blue bubbles service film, voiced

- Alternate rich scenes with plain word scenes: the plain ones let a 163 words a minute voice be followed.
- Every line is joined to the last one: want, obstacle, answer, request, result, doubt, invitation.
- Show one request from start to finish instead of listing services.
- Carry one object across each scene change: logo, button, poster.
- End on a question; put the ask in the post text.
- Plan the music tempo first: 112 BPM gives a beat every 0.53 s for scene changes to land on.
- A spoken film can become a music film: keep the sentences, show each word on a beat, hold the full line about a second, and land the turning word on the drop.

## Recipes we have

- `recipes/question-answer-hook.json`: **Question, ranked answer, one reason, follow**. A 25-35 s talking-head hook that corrects where a beginner should start. Build with `tiktok-hook-video`.
- `recipes/chat-fakeout-showcase.json`: **Chat fake-out, then showcase reveal**. A 25-30 s voiceless 9:16 video that shows off something real on a screen (a site, an app, a product page, a dashboard) by first staging a short chat about it. Build with `none yet`.
- `recipes/kinetic-explainer.json`: **Accusation hook, problem, named fix, before/after, comment ask**. A 35-45 s faceless explainer with a fast voiceover that sells one free resource (a guide, a tool, a template) by first showing what the viewer does wrong. Needs a recorded or approved voice. Build with `video-generation-promo`.
- `recipes/fixed-frame-explainer.json`: **One worked example in a fixed frame: gap, fix steps, one-tap payoff, save**. A 40-60 s faceless how-to that teaches one small fix through one made-up business, with real screen steps in the middle. Good for any tip where a single action is the lesson. Needs a recorded or approved voice and one screen recording. Build with `reverse-engineering-video`.
- `recipes/talking-head-type-behind.json`: **Talking head with keywords behind the speaker, re-framed per phrase, one cutaway**. The first 10 to 20 s of any talking-head video that introduces a person, a service or an offer: intros, hiring calls, announcement openers. Needs a recording on a plain backdrop. Build with `reverse-engineering-video`.
- `recipes/hero-object-brand-film.json`: **One hero object, one word, many moods**. A 20 to 25 s brand or product film, 16:9 or 9:16, that shows one ability (a tool, an app, a service) without a face and with very few words. Build with `reverse-engineering-video`.
- `recipes/one-card-product-film.json`: **One card, whole task: request, material, wait, result**. A 14 to 18 s film with no voice that shows what a tool, a service or a workflow does from request to result. 16:9 or 9:16. Build with `reverse-engineering-video`.
- `recipes/chat-then-3d-showreel.json`: **Chat wait, then the work**. A 25 to 32 s film without a voice that shows a lot of finished work: showreel, services, finished projects. 16:9. Build with `reverse-engineering-video`.
- `recipes/fixed-mark-logo-wheel.json`: **One fixed mark, a slowing wheel of worlds, then the logo**. A short brand film or logo reveal for a brand with a simple symbol. 9:16 or 16:9, no voice. Build with `reverse-engineering-video`.
- `recipes/glowing-dot-film.json`: **One light that never leaves**. A 25 to 45 s brand or product film with a voice, few words and one small object that can stand for the viewer or the brand Build with `reverse-engineering-video`.
- `recipes/violet-cutout-worlds.json`: **Relit talking head with cut-out worlds**. A 15-35 s talking clip shot in an ordinary room that names things that can be pictured. Build with `reverse-engineering-video`.
- `recipes/ripple-collect-film.json`: **Peek, ripple, collect, ask**. An 8 to 18 s film with no voice that offers one collection of things (a library, a pack, a set of services) and asks for one action. Square or 9:16. Build with `reverse-engineering-video`.
- `recipes/chain-of-shapes-interface-film.json`: **Chain of shapes: chart, score, turn, controls, name**. A 12 to 15 s film without a voice that shows what a tool, a class or a service does as one unbroken chain: effort, result, turning point, what you get, action, name. 16:9. Build with `reverse-engineering-video`.
- `recipes/two-angle-podcast-clip.json`: **Two-angle podcast clip with words behind the speaker**. A 25-35 s single-speaker opinion or lesson, real or AI-made footage, with one plain coloured wall. Build with `reverse-engineering-video`.
- `recipes/podcast-clip-stacked-words.json`: **Podcast clip with stacked yellow-orange words, some behind the head**. A 30-60 s single-speaker opinion or story with a plain coloured wall, filmed or AI-made, using a real voice recording. Build with `yourbrand-podcast`.
- `recipes/through-the-object-film.json`: **Through the object: name, request, three worlds, name**. A 13 to 22 s film without a voice that shows three results of one service, class or tool. 16:9. Needs one object with a strong silhouette and three good pictures. Build with `reverse-engineering-video`.
- `recipes/bright-bubble-service-film.json`: **Bright service film: pile-up, one request, delivered**. A 40 to 60 s voiced film for a service, class or tool that replaces a messy job Build with `reverse-engineering-video`.
