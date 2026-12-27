# Lessons so far (read this before every new video)

What the author learned from the first 11 videos. Lessons from your own videos go to `MY_LESSONS.md`,
which `tools/report.py` rebuilds by itself.

## How to analyze better (method)

- A video with 0 hard cuts can still change on every phrase. Read the soft changes and the fill frames, not the cut count. _(sql-hook-take-10)_
- Whisper base spells Manglish badly. Correct every spoken line from the captions visible in the frames. _(sql-hook-take-10)_
- Phrase starts snapped to the sound are the times to trust (within about 0.1-0.25 s); raw whisper word times drift up to 0.4 s. _(sql-hook-take-10)_
- Music-only audio makes whisper invent words (2 Korean words here). The tool now discards them; with no speech, read every word from the frames. _(chat-fakeout-showcase)_
- A camera move inside a shot (the punch-in at about 9 s) is not caught as a soft change. For chat or UI sections, make a 2 frames-per-second strip of the whole section. _(chat-fakeout-showcase)_
- My first hand-made strip was cropped to the top half and hid the replies. Never crop a strip. _(chat-fakeout-showcase)_
- Instagram gave only 540x960. Enough for structure and motion; small text (time stamps) is hard to read. _(chat-fakeout-showcase)_
- Loudness per second showed the story of the music (dip during the wait, full at the cut). Always compare the loudness curve with the beat times. _(chat-fakeout-showcase)_
- After a rebuild, run measure.py on our own file and compare with the source: here the two hard cuts matched exactly (10.83, 14.6 s) and the music dip matched in shape, but ours was 6 LU too quiet (-23.8 vs -17.7 LUFS) until the level was raised. Always compare loudness. _(chat-fakeout-showcase)_
- A site with small text reads poorly on a floating panel. Capture the page at a narrow viewport (1024 px wide, 2x) so the type is larger; a page that ends in a long text list is a weak ending for the scroll. _(chat-fakeout-showcase)_
- The owner rejected the generated music bed as slop. A rebuild gets a real track with rights or no sound at all; never a synthesized bed. A level match with the source (LUFS) says nothing about whether the sound is good. _(chat-fakeout-showcase)_
- With music under a voice, level-based pauses are false (19 fake pauses listed) and phrases split badly. Fixed in measure.py during this video: above a -40 dBFS floor it now uses whisper word gaps only. _(kinetic-explainer)_
- The cut detector missed two full scene changes (9.2 and 12.3 s) that were fast transitions; they showed up as soft changes with very high picture change (over 50). Treat a soft change above about 50 as a scene change. _(kinetic-explainer)_
- Whisper made 5 errors in 122 words, all on key terms (made up, Claude, fake facts, rewriting, niche). On-screen keywords and the post caption fixed every one: always cross-check key terms against the frames and the caption. _(kinetic-explainer)_
- Compared with the chat Reel: this one has no musical dip, its tension comes from pace. Do not assume the loudness curve always tells the story. _(kinetic-explainer)_
- Rebuild self-check: ours has 5 hard cuts like the source and a picture change about every 1.9 s (5 cuts + 24 soft changes in 46.4 s, source 2.4 s), voice at 152 words a minute against the source's 176-181, loudness -16.8 LUFS. Structure matched; pace is slower on purpose (owner's slow-pace lesson). _(kinetic-explainer)_
- For a voiced rebuild, generate or record the voice FIRST, time every word from it (whisper word times minus 0.1 s matched the silences), and only then set the scene times. Whisper on the clean voice also proof-reads the take: pick the take whose transcript has every number and name right (take 2 lost 'dua puluh tiga'). _(kinetic-explainer)_
- Write tool names the way they are spoken for the voice model ('sequel', 'Postgres', numbers as words), and keep the proper spelling on screen. _(kinetic-explainer)_
- We have no rendered 3D backgrounds; brand gradients carried the colour script (red problem, gold solution, navy ask). That is the main visual gap against the source. _(kinetic-explainer)_
- Design is part of what gets reverse-engineered: the first rebuild matched structure and pace but used our own navy/gold look and read as a different, flatter video. Write design.json from 16 full-size frames (worlds, type roles, components, depth, motion) BEFORE scene code, then compare reference and ours side by side. _(kinetic-explainer)_
- What carried most of the reference's quality: soft-focus landscape plates under a white haze, a sans + one serif-italic word pairing, square white labels with selection handles reused in every scene, glass cards with a second faint frame behind, and flat dark frames with one large coral gradient. _(kinetic-explainer)_
- Do not copy a crop that hides our own subject: the reference cut its product card at the frame edge as a passing transition, but in ours the card IS the thing being shown, and the owner read 'QL / ery' as a mistake (2026-12-17). Anything the scene is about must be fully readable on screen; only decoration may bleed off the edge. _(kinetic-explainer)_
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
- Whisper base mishears clear Malay/English words in a cloned-voice take (orders, dikira): treat its transcript as a timing source only and let the owner judge pronunciation by ear _(fixed-frame-explainer)_
- For a clip under 15 s, read every 0.2 s: the tool's 13 frames missed both pull-outs and the card swaps. measure.py should write 5-per-second full-frame strips by itself for short videos (added in this session). _(talking-head-type-behind)_
- A punch-in with blur was counted as a hard cut (6.23 s). Look at the frames either side of every cut before calling it a new shot. _(talking-head-type-behind)_
- Whisper heard the end of the sentence past the end of the file (last word at 10.35 s in a 9.66 s clip): word times near the end of a cut-off clip are not reliable. _(talking-head-type-behind)_
- ffmpeg on this Mac has no drawtext filter, so strips cannot carry time stamps: keep a fixed frame rate and count tiles (tile n = n / fps seconds). _(talking-head-type-behind)_
- Read the post caption before judging the content: here it says the video is a style exercise, which changes what the numbers mean. _(talking-head-type-behind)_
- The owner's recording had a door, a TV and notices behind him. Apple Vision's foreground mask cut him out cleanly from 1,114 frames; the chair had to be rebuilt from a background plate (average of pixels while he is not covering them), keyed by colour, with the clean left side mirrored because the right side sat in front of a dark door. _(talking-head-type-behind)_
- Whisper base with language auto turned the Malay lines into nonsense; forcing English and then Malay on each take separately gave usable words and times. Run both languages on mixed speech. _(talking-head-type-behind)_
- His footage ends at the shins and his arms reach the frame edge on wide gestures, so the pull-outs stop at 0.8 (the reference goes to about 0.55 and shows the feet). Ask for a wider shot next time. _(talking-head-type-behind)_
- The first generated cutaway (a running track in the sky) was rejected: the owner liked the sky but not the subject. Ask what the cutaway should show before spending credits when the product is not fixed. _(talking-head-type-behind)_
- Self-check of the final file: 38.4 s, 13.4 MB (2.8 Mbit/s, under WhatsApp's 16 MB), -16.3 LUFS. Read as a 2-per-second sheet; not watched in motion and not heard. _(talking-head-type-behind)_
- A scene with no footage of the speaker (the mascot talking) is an insert in the timeline: INS = [before which piece, seconds]; o() adds it, ft() maps our time back to the footage frame, and the sound gets the same silence spliced in before the mascot's line is mixed on top. _(talking-head-type-behind)_
- A wrong word in the owner's take (lejiend.com for lejiend.link) cannot be fixed in his voice: cut the take before the word and let another voice (the mascot) say the right one. _(talking-head-type-behind)_
- Graphics that must sit BEHIND the speaker but be laid out in screen pixels go inside the footage layer with the inverse of its transform (scale(1/s) translateX(-x), same origin). _(talking-head-type-behind)_
- A mascot's voice id is read from that mascot's newest take in ElevenLabs (creative_list_flows, creative_get_flow_node), never from a note: the promo skill's note named the wrong voice for Leo. _(talking-head-type-behind)_
- Sound study: split the reference's audio into bands (below 120 Hz, 120-400, 400-3k, above 6 kHz) and read each per quarter second. A flat low band = a bed; dips in it = drop-outs before hits; onsets in it = impacts to line up against the cut list. _(talking-head-type-behind)_
- Our effects: work/sfx.py synthesizes impact, riser, swish, shimmer and tick, reuses whoosh / pop / chirp / ding we already own, and places them from the same o() mapping as the picture, so a re-cut moves the sound with it. Effects sit about 10 LU under the voice. _(talking-head-type-behind)_
- Music bed made in code (work/bed.py): sub bass, pad, light drums and a small pluck on a 112 BPM grid, with the gain pulled to zero for 0.28 s before each big cut (the reference's drop-out), softer and brighter under the mascot, then ducked by the voice (sidechain) and set about 15 LU under it. _(talking-head-type-behind)_
- A model-made music track is one flat level from start to end (measured: -12 dB every 4 s). The shaping is ours: work/music_fit.py pulls it to zero 0.28 s before each big cut, lowers it under the mascot, lifts it on the proof moment and stops it cleanly before the last frame; then the voice ducks it. _(talking-head-type-behind)_
- Never stop a render that sits in an '&&' chain by killing only the renderer: the chain went on and encoded the cut-short master over the deliverable. Stop the whole chain, or write to a temporary name and move it into place only after the checks. _(talking-head-type-behind)_
- This 20 s clip changes its whole picture 10 times with 0 cuts, but dense strips were only written for clips up to 15 s. measure.py now also writes them up to 45 s when starred soft changes come at least once every 3 s. _(hero-object-brand-film)_
- Whisper on auto language turned French into 'Prepare' and Japanese into 'Mom's the checker'. For a video that mixes languages, cut it at the language changes and run each part in its own language. _(hero-object-brand-film)_
- Follow one object through the whole film before listing scenes: a scene-by-scene reading would have missed that the ball is the main idea. _(hero-object-brand-film)_
- For films built on transitions, make a 20 frames-per-second strip of every hand-off; at 5 per second most are only one or two tiles. _(hero-object-brand-film)_
- The owner found the first cut disconnected: the reference moves from word to word by effect alone, but our film needed a story line. Write the lines as one chain joined by but, so, then, because, and read them without the picture before animating. _(hero-object-brand-film)_
- The owner changed the promise line from free only to free and paid: ask what is free and what is paid before writing a promise line, so both offers are in the first version. _(hero-object-brand-film)_
- Compared with the source, our film is 5 s longer and holds each world a little longer because it carries 23 spoken words, not 12. _(hero-object-brand-film)_
- The logo file had rough edges that only showed on the full-size end card: check brand files at 100% before animating them. _(hero-object-brand-film)_
- Freeze detection found six dead holds that looked fine on contact sheets; a slow push fixed most of them. Run it on every type-led film. _(hero-object-brand-film)_
- The scene change at 4.0 s is as sudden as a cut but was listed only as a small soft change, because both sides are dark. In dark videos check every soft change frame by frame. _(one-card-product-film)_
- The tool's frames had nothing for the button, the pill's middle or the flip. For interface films add one frame per state of the main object before writing the beats. _(one-card-product-film)_
- Six frames per second with time stamps on 640 px tiles was enough to read the interface text; the tool's 360 px dense tiles were not needed after that. _(one-card-product-film)_
- Read the caption first: it says this is a remake, so its design ideas may belong to someone else and we take only the general method. _(one-card-product-film)_
- Rebuild: 16:9 only, on the owner's request. Our version keeps the question readable for about 0.7 s before typing, longer than the source's placeholder, because it carries the message. _(one-card-product-film)_
- Owner on our rebuild: the blurred sideways push between sample clips looked like slop. Replaced by hard cuts on the beat. A transition the reference never used must not be invented as filler; two finished films next to each other need only a cut. _(one-card-product-film)_
- Owner on the 21 s rebuild: rushed, and the result clips did not match the note about a mother. The source's pace fits a product people already know; an offer nobody has seen needs reading time. Now 36 s, and all result scenes come from the one film the note asks for. _(one-card-product-film)_
- The first shot of 12.28 s hides three jumps in framing (2.98, 4.42 and 9.6 s) that the cut detector missed: one moving interface can contain cuts _(chat-then-3d-showreel)_
- A frame strip made with fps=4 can be up to 0.12 s off; use exact times for anything that must match _(chat-then-3d-showreel)_
- Blender with several jobs at once filled memory and the disk: one 3D scene at a time, WebP frames, stop under 2 GB free _(chat-then-3d-showreel)_
- Blender's AgX view makes toy colours dull: use Standard for product objects, AgX for rooms _(chat-then-3d-showreel)_
- Self-check of our version: 25 shots against 23, median shot 0.70 s against 0.75 s, first cut 12.25 s against 12.28 s, -15.0 LUFS against -18.6 _(chat-then-3d-showreel)_
- Check the last frame of every 3D sequence against the cut list: three shots asked for one frame more than was rendered. The two frames at each cut show it at once _(chat-then-3d-showreel)_
- The graphics chip is the limit for Blender: skip rows hidden by black bars, close OBS and plug in the charger; two scenes at once is not faster _(chat-then-3d-showreel)_
- Our first cut copied the speed and shot list and the owner could not follow it: test the sentences alone, in order, before any scene is built _(chat-then-3d-showreel)_
- The calm cut uses 13 pictures with one sentence each; it is what the style now means _(chat-then-3d-showreel)_
- measure.py listed 14 shots; a frame-by-frame count gave about 30. It ignores any cut within 0.2 s of the last one. For clips under 15 s, list every frame that changes more than twice as much as its neighbours before writing the beats. _(fixed-mark-logo-wheel)_
- The sound-bed test reads very close hits as a constant bed. Check the level in the longest gap between hits before writing 'music'. _(fixed-mark-logo-wheel)_
- Write the gaps between cuts in frames, not seconds: the slowing pattern shows at once in frames. _(fixed-mark-logo-wheel)_
- Measure the position of anything that seems fixed. Here it showed that the background does all the moving. _(fixed-mark-logo-wheel)_
- Our first rebuild borrowed three pictures too closely (lit key, blurred word list, side menu). Before building, write next to every reference picture what ours shows instead; only the technique may match. _(fixed-mark-logo-wheel)_
- Stills hid two faults that a 10 frames a second strip of the wheel showed at once: a later story picture repeated in the wheel, and a sentence lying on a photo edge. _(fixed-mark-logo-wheel)_
- Two blind rounds. Round 1: both judges doubted ours was studio work. Round 2, after new pictures: both said studio work (about 65 of 100 sure) and technique only. The reference still scored higher on composition, type, colour and light. _(fixed-mark-logo-wheel)_
- The owner found our 20 s version too fast to understand. In a film that must explain, every picture with words stays 2 s and every story scene 3 to 6 s; the reference's cut speed is not copied. _(fixed-mark-logo-wheel)_
- The owner called our coded effects slop: 69 beeps, bells, ticks and typing clicks in 36 s. Use few effects (about one per scene), real recorded-style sounds, each tied to something seen, and no riser or clock ticks. _(fixed-mark-logo-wheel)_
- 0 real cuts: the detector reported 3 shots, but the changes at 5.0 and 26.0 s are fast flashes. Read films like this at 5 fps, then the hand-offs at 20 fps _(glowing-dot-film)_
- The word times that come with an ElevenLabs take were up to 0.4 s off and cut the first sound of one word. Measure word edges from the loudness of the file before slicing _(glowing-dot-film)_
- Judge colour side by side with reference frames from the first still: our first cloth looked fine alone and was clearly too yellow next to it _(glowing-dot-film)_
- A 15.23 s clip misses the automatic dense strips, whose limit is 15 s; made by hand here, the limit is now 20 s. _(violet-cutout-worlds)_
- A picture-in-picture showcase hides cuts: the frame around it never changes, so the detector reported 0 cuts although the After card has seven scene changes. Crop to the inner card first. _(violet-cutout-worlds)_
- ChatGPT cut-outs with black clothes or hair came back see-through (only 10 to 34% solid). Ask for lit mid tones and test each cut-out on a plain green page before building. _(violet-cutout-worlds)_
- Rendering in six parallel parts made a 30 s film in about 25 s, so a full render is cheaper than a long debate over stills. _(violet-cutout-worlds)_
- Putting two finished videos on one page with ffmpeg shifted the violet. Name the colour matrix on every video input (scale in_color_matrix=bt709), overlay in RGB (format=gbrap / gbrp), then measure the card against the full film: the difference was 0.8 to 2.1 of 255 after the fix. _(violet-cutout-worlds)_
- A Before and After promo costs almost nothing once the film exists: one page image, two rounded masks and one ffmpeg command made a 30 s video in about 6 seconds. Offer it with every talking-head rebuild. _(violet-cutout-worlds)_

## What works in videos

### SQL hook (our own): SQL before Python and AI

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
- The problem is told from the customer's side in first person; the fix is told to the owner. The switch is what makes it feel like a story.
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
- This film has no call to action. Ours needs one if it must bring people to the class.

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
- The owner liked this version (2026-12-27) and asked at once for a second video to promote himself: a finished film is also the raw material for a Before and After.

## Recipes we have

- `recipes/sql-hook-take-10.json`: **Question, ranked answer, one reason, follow**. A 25-35 s talking-head hook that corrects where a beginner should start. Build with `tiktok-hook-video`.
- `recipes/chat-fakeout-showcase.json`: **Chat fake-out, then showcase reveal**. A 25-30 s voiceless 9:16 video that shows off something real on a screen (a site, an app, a course page, a dashboard) by first staging a short chat about it. Build with `none yet`.
- `recipes/kinetic-explainer.json`: **Accusation hook, problem, named fix, before/after, comment ask**. A 35-45 s faceless explainer with a fast voiceover that sells one free resource (a guide, a class, a template) by first showing what the viewer does wrong. Needs a recorded or approved voice. Build with `video-generation-promo`.
- `recipes/fixed-frame-explainer.json`: **One worked example in a fixed frame: gap, fix steps, one-tap payoff, save**. A 40-60 s faceless how-to that teaches one small fix through one made-up business, with real screen steps in the middle. Good for our SQL, data and AI tips where a single query or prompt is the lesson. Needs a recorded or approved voice and one screen recording. Build with `reverse-engineering-video`.
- `recipes/talking-head-type-behind.json`: **Talking head with keywords behind the speaker, re-framed per phrase, one cutaway**. The first 10 to 20 s of any talking-head video where the owner introduces himself, a class or an offer: intros, hiring or enrolment calls, announcement openers. Needs a recording on a plain backdrop. Build with `reverse-engineering-video`.
- `recipes/hero-object-brand-film.json`: **One hero object, one word, many moods**. A 20 to 25 s brand or product film, 16:9 or 9:16, that shows one ability (a tool, a class, a service) without a face and with very few words. Build with `reverse-engineering-video`.
- `recipes/one-card-product-film.json`: **One card, whole task: request, material, wait, result**. A 14 to 18 s film with no voice that shows what a tool, a service or a workflow does from request to result. 16:9 or 9:16. Build with `reverse-engineering-video`.
- `recipes/chat-then-3d-showreel.json`: **Chat wait, then the work**. A 25 to 32 s film without a voice that shows a lot of finished work: showreel, services, class results. 16:9. Build with `reverse-engineering-video`.
- `recipes/fixed-mark-logo-wheel.json`: **One fixed mark, a slowing wheel of worlds, then the logo**. A short brand film or logo reveal for a brand with a simple symbol. 9:16 or 16:9, no voice. Build with `reverse-engineering-video`.
- `recipes/glowing-dot-film.json`: **One light that never leaves**. A 25 to 45 s brand or class film with a voice, few words and one small object that can stand for the viewer or the brand Build with `reverse-engineering-video`.
- `recipes/violet-cutout-worlds.json`: **Relit talking head with cut-out worlds**. A 15-35 s talking clip shot in an ordinary room that names things that can be pictured. Build with `reverse-engineering-video`.
