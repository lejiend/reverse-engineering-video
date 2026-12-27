# Script for our version: one SQL tip (COUNT versus COUNT DISTINCT)

From the recipe "One worked example in a fixed frame: gap, fix steps, one-tap payoff, save". 9:16, no face.
The tip: `COUNT(*)` on an orders table counts orders, not customers. `COUNT(DISTINCT customer_id)` counts customers.
The worked example: a small coffee shop in Penang. The narrator plays the boss (the point-of-view switch).
137 words (numbers spelled out for the voice). At the owner's pace (about 150 words a minute) that is about 55 s. The source runs 240 words a minute;
ours is slower on purpose (his standing lesson: slow pace, one screen per item). Times are a plan; real times come from the voice.

| # | Time | Role | Voice (Manglish) | Title label | Stage (design follows design.json: paper desk, ink drawings, cut-out cards) | Chapter |
|---|---|---|---|---|---|---|
| 1 | 0-6 | hook | Kalau nombor dalam report awak selalu lain dari nombor boss, ini satu benda saya akan check dulu. | Report awak / Lain dari nombor boss? | Two number cards (1,240 and 310) fly in and refuse to line up; a "not equal" mark between them | SOALAN |
| 2 | 6-10 | example: set the scene | Katakan awak kerja dengan satu kedai kopi di Penang. | Kedai kopi, Penang | Ink drawing of a coffee cup, then a pan along a row of shophouses | SOALAN |
| 3 | 10-14 | example: the line | Boss tanya: berapa ramai customer kita bulan ni? | Soalan boss | One cut-out card with that question | SOALAN |
| 4 | 14-19 | problem: the gap | Awak tulis COUNT star dari table orders. Jawapan: seribu dua ratus empat puluh. | Query awak | Editor card: `SELECT COUNT(*) FROM orders` types itself; result 1,240 | QUERY |
| 5 | 19-23 | problem: what it costs | Boss pelik. Kedai kecil je, mana datang seribu dua ratus orang? | Boss pelik | The shop drawing with a tiny counter; black tag "1,240 orang?" | QUERY |
| 6 | 23-28 | fix: why | Sebab Kak Aminah datang dua belas kali, dan dia dikira dua belas kali. | Satu orang, 12 baris | Orders table card: the same name highlighted on 12 rows | SEBAB |
| 7 | 28-33 | fix: the change | Tukar satu benda je. COUNT DISTINCT customer id. | Tukar satu benda | Same editor card: `*` is replaced by `DISTINCT customer_id`, type-on | BAIKI |
| 8 | 33-39 | result: choose | Sekarang ada dua nombor. Seribu dua ratus empat puluh, dan tiga ratus sepuluh. Yang mana jawab soalan boss? | Yang mana? | Two answer cards side by side: 1,240 and 310 | PILIH |
| 9 | 39-44 | result: the fix itself | Yang pertama tu jumlah order. Yang kedua, jumlah customer. Boss tanya customer. | Order vs customer | Labels drop under each card; the 1,240 card gets a close mark; the boss's question card from beat 3 returns (callback) | PILIH |
| 10 | 44-47 | payoff | Satu perkataan, nombor awak terus sama dengan nombor boss. | Sama dengan boss | 310 lines up with the boss's 310; a tick | SIAP |
| 11 | 47-52 | call to action | Untuk yang baru belajar SQL: save video ni, cuba pada table awak sendiri. Kelas SQL free ada kat caption. | Save, cuba sendiri | Same scene; a bookmark icon ticks | SIMPAN |

## What is checked
- The SQL is right: `COUNT(*)` counts rows of `orders`; `COUNT(DISTINCT customer_id)` counts different customers.
  On screen the query also carries a date filter for "bulan ni" so the picture matches the question.
- The numbers are made up for the example and consistent (1,240 orders by 310 customers, about 4 visits each).
  "Kak Aminah" is a made-up customer.
- Words for the voice model: "COUNT star", "customer id", numbers as words. Proper spelling on screen.

## What changed from the source's structure, and why
- No screen recording of an app's settings: the fix is one word in a query, so the steps are drawn as our own editor card.
- The "customer's point of view" becomes the boss's point of view: he asks the question and reacts to the answer.
- Slower voice, so 11 beats in about 50 s instead of 46 s at 240 words a minute.

## Frame (same on every scene)
Header: LEJIEND left, "CONTOH: KEDAI KOPI" right. Title label, stage, caption box with word highlight,
progress bar with the six chapters above. Our own mascot as the single accent colour (see design.json).

## Sound
Voice: the owner's recording, or his cloned voice if he says so. No generated music. A real track or none.

## Post caption (draft)
Report tak sama dengan nombor boss? Selalunya sebab ni:

COUNT(*) kira baris. COUNT(DISTINCT customer_id) kira orang.

Cuba pada table awak sendiri:
SELECT COUNT(DISTINCT customer_id) FROM orders;

Nak belajar SQL dari asas? Belajar di Blueprint memang free. Kalau awak rasa terbantu, kami terima gift dengan gembira: itu yang buat pembelajaran kekal free untuk semua dan sokong bisnes kami.

https://blueprint.lejiend.com/blueprints/sql-query-fundamentals-with-postgresql

#sql #postgresql #belajarsql #dataanalyst #lejiend
