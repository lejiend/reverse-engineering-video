"""Every word gets its place on the beat (112 a minute). Writes film/words.js.
Columns: number used by the scenes, words, first beat, beats between words. Keep the number of words in each line, or change the same numbers in film.js.
Words marked as events (draft, check, scan...) are not drawn: they only give a time."""
import json
L = [
    (12, ["Many", "want to", "learn", "AI."], 8.3, .45),
    (16, "But every week there is something new.".split(), 11.5, .45),
    (23, "Everybody says you must try this.".split(), 16.1, .36),
    (29, "So you freeze,".split(), 21.6, .4),
    (32, "and never even start.".split(), 24, .42),
    (36, "Must you learn every tool first?".split(), 26.7, .36),
    (42, ["No."], 30, 0), (43, ["One"], 31.9, 0), (44, ["job", "first."], 33.1, .4),
    (48, "We start from your own work.".split(), 36.4, .42),
    (54, "Say you sell cakes.".split(), 42.3, .45),
    (65, ["draft"], 51, 0), (67, ["check"], 53, 0), (69, ["fix"], 54, 0), (70, ["done"], 56, 0),          # events
    (71, "When one is done, add more.".split(), 59.3, .48),
    (77, ["Automation"], 64, 0), (78, ["Business"], 66, 0), (79, ["Marketing"], 68, 0), (80, ["Video"], 70, 0), (81, ["Coding"], 72, 0),
    (85, ["scan"], 76, 0), (87, ["question"], 83.2, 0), (92, ["answer"], 85.5, 0),                           # events
    (94, ["Pick", "one."], 90, .5), (96, ["Try", "one."], 92, .5), (98, ["Finish", "one."], 94, .5),
    (100, "So, which job first?".split(), 97.2, .5),
]
B = 60 / 112
W = [["", 999, 999] for _ in range(104)]
for a, w, s, g in L:
    for i, x in enumerate(w):
        W[a + i] = [x, round((s + i * g) * B, 3), 999]
open("film/words.js", "w").write("const WT=" + json.dumps(W) + ";const B=60/112,END=104*B;\n")
