# Script for our version: intro to Lejiend (the owner's own recording)

The owner's words are his own, from his recording one phone clip (91.5 s). I kept the last good take of each line
and removed failed starts, retakes, long pauses, every "So" and the spoken "lejiend.com" (the address is lejiend.link).
A short breath stays between sentences and "Assalamualaikum" runs to its end. Leo (the mascot, his own voice from
the last Leo, Lea and Leji video) asks one question, answers it and gives the address. 51.6 s in all ("Alright" after "enough of that" also cut). The opening "Bismillah" was cut on the owner's word (2026-12-19), so every later row starts 2.4 s earlier than the table says.

**Examples of our works:** the big board is a real job (Client brand brand design, the owner's picture). The three
small cards (Kira, Papan, Soal) are made up and marked SAMPLE on screen.

| # | Our time (s) | Who | Said | Big word on screen | Picture |
|---|---|---|---|---|---|
| 1 | 0-1.6 | Owner | Hi, I'm Lejiend, | Lejiend | Negative flash, dot ring, push-in. The name grows behind the head |
| 2 | 1.6-3.9 | Owner | founder of Lejiend Education. | Founder / Lejiend Education | Pull-out, logo card; "Lejiend Education" types in on one row, each letter re-forming from broken pieces |
| 3 | 6.3-8.8 | Owner | You guys must tertanya apa yang kami buat. | apa yang kami buat? | Punch-in, huge question mark behind the head |
| 4 | 8.8-12.2 | Owner | Apa yang kami buat adalah education technology, | Education Technology | He moves right, three cards stack on the left |
| 5 | 12.2-16.35 | Owner | and especially nowadays, we focus on AI first. | AI FIRST | Sky plate with the robot, snap zoom |
| 6 | 16.35-20.2 | Leo | Eh, AI first? Maksudnya apa tu? | AI first? | Speech panel above the robot, sound bars beside his name |
| 7 | 20.2-29.45 | Leo | Senang je. AI untuk video editing, websites, design, automation workflow corporate, dan business automation! | AI untuk + 5 rows | Each service pops in as a numbered row on its word |
| 8 | 29.45-32.2 | Owner | Interested to know examples of works? | Examples | Negative flash back to him |
| 9 | 32.2-34.8 | Owner | Here are examples of our works, | Brand design: Client brand | He shrinks, opens his arms; the brand board flies in behind him with a shine, glow, sparks |
| 10 | 34.8-38.2 | Owner | and here also is example of our works. | Kira / Papan / Soal | Board lifts, three cards drop to his fingertips; counter runs, chart draws, quiz answer ticks |
| 11 | 38.2-40.5 | Owner | Okay, enough of that. | pill | Everything shoots up and away, he snaps back to full size |
| 12 | 40.5-45.8 | Owner | Next, if you're interested in our works and you want to get premium value of our works, | Premium | Big word behind the head |
| 13 | 45.8-47.0 | Owner | you can contact us at | pill | Pull-out, logo card |
| 14 | 47.0-51.3 | Leo | Lejiend dot link! Tekan WhatsApp, terus chat dengan kami. | lejiend.link | Sky plate, address, green WhatsApp button |
| 15 | 51.3-54.8 | Owner | See you guys there. Assalamualaikum. | lejiend.link / Assalamualaikum | Address stays above him, 1.3 s hold |

## Sound
The owner's voice, cleaned and levelled, and Leo's voice (ElevenLabs).
57 short effects of our own sit on the picture hits (list with times and reasons: `rebuild/work/sfx_events.json`):
a low impact on each big word and each cut that lands, a rising noise before the sky cutaway and before the examples,
swishes on re-frames, pops that climb in pitch for Leo's five rows and the three cards, a robot chirp when Leo starts,
a shimmer on the brand board, ticks while the counter runs, a ding on the quiz answer and on the WhatsApp button.
Music: a track made for this video with the ElevenLabs music model on the owner's yes (2026-12-19, 2,139 credits; file `rebuild/music/lejiend-intro-bed.mp3`): 112 BPM, D minor, sub bass, soft pad, light drums, small pluck, no vocals. `rebuild/work/music_fit.py` fits it to our cut: silent for a quarter second before each big cut as the reference's bed does, softer under Leo, a little louder on the examples, clean stop before the last frame, ducked by the voice, about 16 LU under it. The earlier bed composed in code is kept as `rebuild/work/bed.py`.

## For the next recording
- A plain wall with nothing on it and no door behind the chair: the chair's right side had to be rebuilt by mirroring.
- Keep hands inside the frame: at wide gestures the arms are cut by the frame edge, so I cannot shrink you there.
- Leave more space above the head and show the feet: then the pull-outs can go as far as the reference.
