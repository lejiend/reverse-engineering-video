# Breakdown: SQL hook (our own): SQL before Python and AI

A 32 s talking-head hook: one question to the viewer, a ranked answer, one reason, then a follow ask. Every picture is drawn from the words being said, in a code-editor window above or beside the speaker.

## Measured

- 32.4 s, 1080x1920, 29.97 fps
- 1 shots, 0.0 cuts per 10 s, median shot 32.4 s, 6 soft picture changes
- 65 words, first word at 0.25 s, 133 words/min while talking
- Sound bed: quiet: between words the sound stays at -47 dBFS (soft music or room tone; a level cannot tell which)

## Hook

- Type: Direct question to one kind of viewer, then a command to stay
- Picture: Face large and centred from the first frame; a small editor window above him already typing the question (0.0-2.5 s)
- Words: Nak jadi data analyst? Dengar ni dulu.
- Text on screen: The question types itself in the window with the job title in gold; a gold pill with a down arrow repeats the command; word-by-word caption on his chest
- Why it holds: The viewer is named in the first second, the picture moves before he finishes the first word (first sound at 0.25 s), and the three parts do different jobs: face = trust, window = the question, pill = the instruction.

## Beats

| Time | Role | Said | Shown | Text on screen | Edit move |
|---|---|---|---|---|---|
| 0:00.0-0:03.0 | hook | Nak jadi data analyst? Dengar ni dulu. | Face layout: speaker card large, editor window small above him | Typed headline, gold pill 'Dengar ni dulu', caption word by word | Headline types letter by letter; pill pops in at 1.6 s on the second sentence |
| 0:03.0-0:08.2 | answer | Skil pertama yang awak kena kuasai ialah SQL, bukan Python, bukan AI. | Layout glides: window grows to fill the top, speaker shrinks to the bottom right. A query types out and its 'result' is the answer chip | SELECT skill FROM data_analyst ORDER BY penting LIMIT 1; then chips SQL (gold), Python, AI (struck out in red) | Layout change at 3.0 s (biggest picture change in the video); each chip lands on its own word at 5.9, 6.6, 7.1 s |
| 0:08.2-0:16.4 | nuance | Python adalah additional dalam data analyst, dan AI adalah untuk bantu awak selepas awak dah faham fundamental SQL. | The same three chips stay; their labels change as he re-ranks them | Tags change: WAJIB DULU, + TAMBAHAN, BUKAN DULU becomes PEMBANTU; a progress bar fills on the SQL chip | No new scene for 8 s: the existing picture is edited in place (strike clears, colour changes, bar fills) |
| 0:16.4-0:22.5 | reason | Kenapa SQL? Sebab hampir semua company simpan data dalam database. | Window clears to a big two-line question, then office buildings rise, gold dots fall into a database cylinder | Kenapa SQL? / Hampir semua company / DATABASE | Jump cut in the voice at 16.35 s hidden by the scene change; one object per phrase (buildings, dots, database) |
| 0:22.5-0:24.9 | payoff | So itu sebabnya kenapa SQL. | A second query types and returns rows | SELECT * FROM database; | Typing again, echoing the answer beat |
| 0:24.9-0:30.0 | call to action | Follow saya kalau nak belajar SQL dari kosong, banyak lagi di video akan datang. | Layout glides back to the face; in the window a cursor clicks Follow, which turns into Following, then a 5-step learning track lights up | Following, Belajar SQL dari kosong, track 0 > SELECT > WHERE > JOIN > GROUP BY | Second layout change at 25.0 s; the ask is acted out (cursor click) at the word Follow |
| 0:30.0-0:32.4 | end card |  | Full-screen brand card | LEJIEND, FOLLOW UNTUK Belajar SQL dari kosong, a typed query, lejiend.link pill, community line | Fades in line by line after the voice ends |

## Open loops

- 0:00.2 opens: What should someone who wants this job hear first? -> closes 0:05.9
- 0:05.9 opens: Why that skill and not the two popular ones? -> closes 0:22.5
- 0:26.0 opens: What comes after the basics? (the track, answered only in later videos) -> never closed

## Captions

- style: Two to three words at a time, bold white with a dark outline, the word being spoken turns gold
- position: On his chest in the face layout; centred under the window in the art layout
- keywords: SQL, Python, AI, data, analyst, database, Follow stay gold

## Sound

- voice: Close, steady, about 133 words a minute, 65 words in 30 s
- bed: Very quiet bed under the voice (about -47 dBFS between words)
- effects: Typing while text types, a whoosh on each layout or scene change
- pauses: None longer than 0.6 s: the pauses in the recording were trimmed

## Call to action

- ask: Follow, with a reason (learn it from zero) and a promise (more videos coming)
- when: 24.95 s, 77% of the way in, after the payoff
- shown_as: The follow button is clicked on screen, then a learning track, then the end card with the link

## The craft (term: plain meaning)

| Term | Area | In plain words | Where | Why it works | How we make it |
|---|---|---|---|---|---|
| Kinetic typography | motion | Text that is animated as the main visual. | 0.3-2.5 s headline types out (h_0000500, h_0001500) | The question is read while it is heard | typed() helper in scenes.html |
| Type-on | motion | Text appearing letter by letter like typing. | 3.1 s query (c_0003300), 22.5 s second query (f_0022880) | Looks like the real tool being used | typed() with typing clicks in sfx |
| Layout change (2.5D glide) | camera | The frame is rearranged smoothly: the speaker shrinks and the stage grows. | 3.0 s and 25.0 s (c_0003300, c_0025330) | Works like a cut without losing the speaker | hook.json layout, 0.45 s glide |
| Pop-in with stagger | motion | Items grow in one after another. | chips at 5.9, 6.6, 7.1 s (c_0006470) | One item per spoken word | pop() per beat |
| Jump cut | edit | A cut inside the same shot to remove a pause. | 16.35 s (c_0016650), hidden by a scene change | Keeps pace without the viewer noticing | hook.json keep ranges |
| Word-by-word captions | motion | Subtitles shown two or three words at a time with the spoken word highlighted. | whole video, e.g. h_0001000 | Readable with sound off | hook.json captions and gold list |
| SFX tied to motion | sound | Short sounds on things that move: typing clicks and whooshes. | whoosh near 3.0 s (sound starts before the voice at 3.1 s) | Makes graphics feel physical | hook.json sfx typing / whoosh |

## Signature moves

1. **The words decide the picture** (chips at 5.9, 6.6, 7.1 s, each on its own word). Ours: tiktok-hook-video beat sheet: one beat per phrase
2. **Two layouts, used with intent** (changes at 3.0 s and 25.0 s (frames c_0003300, c_0025330)). Ours: hook.json layout: face for hook and ask, art for the explanation
3. **The topic's own tool is the stage** (editor window from 0.0 s, query typed at 3.1 s). Ours: scenes.html stage themed to the topic
4. **Edit the picture in place instead of replacing it** (8.25-16.4 s, frames f_0008506 to f_0014614). Ours: keep one scene, animate labels and colours
5. **Act out the call to action** (cursor click at 25.0 s (frame c_0025330)). Ours: Follow button scene in the face layout
6. **Hide voice cuts under a scene change** (16.35 s soft change (frame c_0016650)). Ours: put keep-range seams where the stage changes
