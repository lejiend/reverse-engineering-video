# Sound plan

**Status:** made and used. Priced first, approved as one total of 854 credits, one take per item, 854 credits charged.
**Route:** ElevenLabs first, one take per item. An item with no good result falls back to the code version (`sound.py`), item by item. All six were usable, so no fallback was needed.
**Voice:** none. The film has no speaker, same as the reference.

## What the sound has to do

Measured in the reference (levels only, nobody has heard it for this study):

- Almost no low end before the first ripple, then a sudden deep arrival just after the world changes.
- A steady low pulse, one hit about every 0.47 s (close to 128 beats a minute).
- The deepest moment is when the page goes black; then it fades under the name.

Ours keeps that shape at 120 beats a minute, because the tiles land every half second (7.5, 8.0, 8.5, 9.0 s) and the world changes at 4.0 s.
We do not know whether the reference's music is a known track. No song, artist or creator is named in any prompt.

## The list

"Cue" is the moment that must match the picture. "Ask for" is the length to request; "Used" is what stays in the film after trimming.

| # | Item | Cue in the film | Used | Ask for | Level against the music |
|---|---|---|---|---|---|
| 1 | Music bed | 0.0 to 18.5 s | 18.5 s | 20 s | the base |
| 2 | Bag peeks up | starts 0.05 s, loudest 0.3 s | 0.6 s | 1 s | about 8 LU under |
| 3 | First ripple opens the sky | starts 3.7 s, loudest exactly 4.0 s | 0.9 s | 1.5 s | about equal; the music is nearly silent here |
| 4 | Four tiles land in the bag | 7.5, 8.0, 8.5, 9.0 s | 4 x 0.4 s | 4 s, one recording with four landings | about 4 LU under |
| 5 | Zip closes | 9.35 to 9.85 s | 0.5 s | 1 s | about 6 LU under |
| 6 | Second ripple clears the page | starts 12.25 s, loudest exactly 12.5 s | 0.75 s | 1.5 s | about 3 LU under |

Six items to generate. No sound on purpose for: the words and pills, the tiles popping in, the sparkles, the zip opening at 6.85 s (it would crowd the
first landing), and the logo letters. The deep note as the page goes dark at 16.0 s belongs to the music, so it is not a seventh item.

## The prompts

**1. Music bed** (music tool, instrumental, 20 s)

> Instrumental, 120 BPM, D major, warm and curious, like opening a school bag on the first morning of something new. Opens with only soft felt piano notes
> and a thin airy pad, with no bass and no drums, for the first 4 seconds. At 4 seconds a round, deep, soft kick on every beat and a warm sub bass arrive together,
> with muted plucked strings playing a simple hopeful pattern and a light brushed shaker. Stays steady and uncluttered until 12 seconds. From 12.5 seconds it thins to
> pad, sparse piano and one soft kick per bar. At 16 seconds one long, deep, warm final chord that rings out and fades to silence. Close, natural, small-room
> sound. No vocals, no claps, no risers, no cymbal crashes, no synth lead, no corporate ukulele.

It did miss these seconds: the deep hits came at 8 s, not 4 s, and not on every beat. It was cut on its own half-second grid instead of bought again (see "What came back").

**2. Bag peeks up** (sound effects tool, 1 s)

> A small padded canvas school backpack pushed up quickly past the edge of a wooden desk: one short soft rub of thick fabric, ending in a tiny padded bump.
> Close microphone, dry room, gentle, no zip, no footsteps, no music.

**3. First ripple opens the sky** (sound effects tool, 1.5 s)

> A slow, deep swell of water pushed outward from the centre of a still pond, heard from just under the surface, swelling for a third of a second and then opening
> into a breath of warm outdoor wind over a wide grass field. Soft and round, no splash, no electronic sweep, no cinematic boom, no music.

**4. Four tiles land in the bag** (sound effects tool, 4 s)

> Four separate soft landings, one per second, with silence between them: a thick palm-sized rubber tile dropped into a half-full padded canvas backpack. Each is a
> short muffled thump with a little fabric give, each slightly different, the last one a touch deeper and fuller. Close microphone, dry room, no clatter, no plastic
> click, no music.

One recording gives four natural variations for the price of one item. Each landing is cut out and placed on its own time.

**5. Zip closes** (sound effects tool, 1 s)

> One quick, confident pull closing a chunky nylon zip along the curved top of a school backpack, half a second long, small rounded teeth meeting, speeding up slightly
> and ending with a soft stop against thick fabric. Close microphone, dry room, warm not sharp, no metal jingle, no music.

**6. Second ripple clears the page** (sound effects tool, 1.5 s)

> A soft underwater swell of a still pond, small and light, drawing outward for a quarter of a second and leaving clean quiet air, as if a page has just been wiped
> blank. Soft, round, no splash, no electronic sweep, no boom, no music.

## Choosing and mixing

- Judge each item against its picture. A thin, sharp, clicky or "stock whoosh" result is rejected and that item uses the code version.
- Put the loudest moment of items 3 and 6 on the frame where the world changes (4.0 s and 12.5 s). Find it by measuring the file, not from its label.
- Finished film: about -15 LUFS, peak about -2 dBFS. The first sound, made in code, was -16.0 LUFS; the reference is about -14.
- Someone has to listen before it is posted: Claude can only measure sound.

## What came back

Models: `eleven_music_v2_5` (instrumental) for the music, `eleven_text_to_sound_v3` for the effects (prompt influence at its default, loop off). Only the prompts were sent.
"Charged" adds up to the 854 credits the tool took for the six items.

| # | Item | Charged | Result | How it is used |
|---|---|---|---|---|
| 1 | Music bed | 764 | used | Soft for 8 s, then deep hits, last chord at 16 s. Cut on its half-second grid: film 0 to 3.7 s = music 0 to 3.7; 4 to 12.35 = music 8 to 16, then its 12 s hit; 12.5 to 16 = music 4.5 to 8 (soft); 16 to the end = music 16 on |
| 2 | Bag peeks up | 10 | used | Bump on 0.30 s, -27 dB |
| 3 | First ripple | 15 | used | Loudest on 4.0 s, -20 dB. Airy, with almost nothing below 120 Hz, so the music carries the deep arrival |
| 4 | Four landings | 40 | used | Came back as two landings, each with a second bounce. Cut into four pieces for 7.5, 8.0, 8.5 and 9.0 s, about -19 dB, the last one louder |
| 5 | Zip closes | 10 | used | From 9.34 s, -23 dB |
| 6 | Second ripple | 15 | used | Loudest on 12.5 s, -23 dB |
| | **Total** | **854** | 6 used, 0 rejected | |

Placing, cutting and levels: `sound-mix.py`. Nobody has listened yet: every choice above comes from measuring the files.

## What to do next time

- A music prompt does not control exact seconds. Ask for a piece with a clear soft part and a clear full part, then cut on its beat.
- Measure each file before placing it: loudest moment, length, how much is below 120 Hz. The label says what was asked for, not what came back.
- Several hits in one recording may come back fewer than asked, with bounces. Leave room to cut the bounces out as hits of their own.
- Price by the item before asking for the yes; the music was about nine tenths of the total here.
