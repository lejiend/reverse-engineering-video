"""Bed and a few soft effects, all made in code for this cut. 120 beats a minute (one beat = 0.5 s). Writes work/mix.wav.
No low end before the first ripple; it opens on 4.0 s, thins out for the ask, one deep chord as the page goes dark at 16.0 s, then a fade."""
import os, re, subprocess, wave
import numpy as np
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "work"))
SR = 48000; END = 18.5; N = int(END * SR); T = np.arange(N) / SR; rng = np.random.default_rng(11)
RING1, WORLD, FALLS, ZIP, RING2, OUT, DARK = 3.77, 4.0, (7.5, 8.0, 8.5, 9.0), 9.35, 12.27, 12.5, 16.0     # same times as TM in scene.html
hz = lambda m: 440 * 2 ** ((m - 69) / 12)


def filt(x, lo=0, hi=0):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); m = np.ones(len(f))
    if hi: m /= np.sqrt(1 + (f / hi) ** 6)
    if lo: m *= 1 - 1 / np.sqrt(1 + (f / lo) ** 6)
    return np.fft.irfft(X * m, len(x))


def add(b, x, t, g=1., pan=0.):
    i = int(t * SR)
    if i >= N: return
    x = x[:N - i]
    b[i:i + len(x), 0] += x * g * (1 - max(pan, 0)); b[i:i + len(x), 1] += x * g * (1 + min(pan, 0))


def room(b, secs=1.5, wet=.25):                          # soft reverb: decaying noise, a different one per side
    n = int(secs * SR); t = np.arange(n) / SR; o = b.copy()
    for c in (0, 1):
        ir = filt(rng.normal(size=n) * np.exp(-t * 4.2 / secs * 1.5), 250, 5200); ir /= np.sqrt((ir ** 2).sum()); m = N + n
        o[:, c] += wet * np.fft.irfft(np.fft.rfft(b[:, c], m) * np.fft.rfft(ir, m), m)[:N]
    return o


# D major, two seconds each: D add9, B minor 7, G add9, A sus
CH = [(38, (62, 66, 69, 76)), (35, (62, 66, 69, 74)), (31, (62, 67, 71, 74)), (33, (62, 64, 69, 76))]
pad, keys, low = np.zeros((N, 2)), np.zeros((N, 2)), np.zeros((N, 2))
for k in range(8):
    s = k * 2.0; root, notes = CH[k % 4]; n = int(2.7 * SR); t = np.arange(n) / SR; e = np.clip(t / .35, 0, 1) * np.clip((2.7 - t) / .7, 0, 1)
    for c, det in ((0, -.05), (1, .05)):
        p = sum(np.sin(2 * np.pi * hz(m + det * w) * h * t + rng.uniform(0, 6)) / h ** 1.9 for m in notes for w in (1, -.6) for h in (1, 2, 3))
        i = int(s * SR); q = p[:N - i] * e[:N - i] * .045; pad[i:i + len(q), c] += q


def key(m, dur=1.1, b=1.):                               # round, felt-like key, no click
    t = np.arange(int(dur * SR)) / SR; f = hz(m)
    return (np.sin(2 * np.pi * f * t) + .28 * b * np.sin(4 * np.pi * f * t) * np.exp(-t * 5) + .08 * b * np.sin(6 * np.pi * f * t) * np.exp(-t * 9)) * np.clip(t / .006, 0, 1) * np.exp(-t * 4.2) * np.clip((dur - t) / .15, 0, 1)


TUNE = [(0, 0), (.75, 2), (1.5, 1)]                       # sparse at first
for k in range(8):
    s = k * 2.0; notes = CH[k % 4][1]; full = WORLD <= s < 12
    for b, j in (TUNE if not full else [(0, 0), (.5, 2), (.75, 3), (1.25, 1), (1.5, 2)]):
        at = s + b
        if RING1 - .15 < at < WORLD or RING2 - .1 < at < OUT or at > 15.4: continue
        add(keys, key(notes[j] + (12 if j != 3 else 0)), at, .17 if full else .15, (-.35, .3, -.1, .4)[j])


def bass(m, dur):
    t = np.arange(int(dur * SR)) / SR; f = hz(m)
    return (np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t) + .1 * np.sin(6 * np.pi * f * t)) * np.clip(t / .012, 0, 1) * np.exp(-t * 3.2) * np.clip((dur - t) / .06, 0, 1)


def pulse():                                             # soft low push on every beat
    t = np.arange(int(.34 * SR)) / SR
    return np.sin(2 * np.pi * np.cumsum(47 + 60 * np.exp(-t * 34)) / SR) * np.clip(t / .004, 0, 1) * np.exp(-t * 13) * np.clip((.34 - t) / .05, 0, 1)


for q in np.arange(WORLD, 12.2, .5):
    k = int(q // 2) % 4; add(low, pulse(), q, .52 if q % 1 == 0 else .36); add(low, bass(CH[k][0] + 12, .5), q + (0 if q % 1 == 0 else .25), .30)
for q in np.arange(13, 15.4, 1.): add(low, pulse(), q, .26); add(low, bass(CH[int(q // 2) % 4][0] + 12, .8), q, .2)
brush = lambda: filt(rng.normal(size=int(.12 * SR)), 5000, 10500) * np.exp(-np.arange(int(.12 * SR)) / SR * 38)
for q in np.arange(WORLD + .25, 12.2, .5): add(pad, brush(), q, .028, .2)
bed = room(pad * 1.0 + keys, 1.7, .32)
gate = lambda pts: np.interp(T, *zip(*pts))
bed *= gate([(0, .0), (.25, .8), (RING1 - .2, .9), (RING1 - .05, .12), (WORLD - .02, .12), (WORLD, 1), (RING2 - .05, 1), (RING2 + .08, .15), (OUT - .02, .15), (OUT, .72), (15.5, .7), (15.75, .1), (DARK, .1), (DARK + .02, 0), (END, 0)])[:, None]
low *= gate([(0, 0), (WORLD - .01, 0), (WORLD, 1), (RING2, 1), (OUT - .05, 0), (OUT, .9), (15.6, .9), (15.8, 0), (END, 0)])[:, None]
fin = np.zeros((N, 2))                                   # closing chord
t = np.arange(int(2.5 * SR)) / SR; e = np.clip(t / .012, 0, 1) * np.exp(-t * 1.25) * np.clip((2.45 - t) / .9, 0, 1)
for c, det in ((0, -.04), (1, .04)): fin[int(DARK * SR):, c] += (sum(np.sin(2 * np.pi * hz(m + det) * t) * g for m, g in ((38, .55), (50, .3), (57, .15), (62, .12), (66, .09), (69, .08), (76, .05))) * e)[:N - int(DARK * SR)] * .62
add(fin, pulse(), DARK, .8); fin = room(fin, 1.8, .25) * gate([(0, 0), (DARK - .01, 0), (DARK, 1), (17.4, 1), (18.42, 0), (END, 0)])[:, None]

fx = np.zeros((N, 2)); EV = []


def air(peak, before, after, lo, hi, g, why):            # a breath of air that swells into the change
    n = int((before + after) * SR); x = np.arange(n) / SR; e = np.where(x < before, (x / before) ** 2.4, np.clip(1 - (x - before) / after, 0, 1) ** 2)
    for c in (-1., 1.): add(fx, filt(rng.normal(size=n), lo, hi) * e, peak - before, g, c * .9)
    EV.append((peak, why))


def thud(t0, g, why, f0=78):                             # something soft landing in cloth
    x = np.arange(int(.4 * SR)) / SR
    add(fx, np.sin(2 * np.pi * np.cumsum(f0 + 55 * np.exp(-x * 30)) / SR) * np.exp(-x * 15) * np.clip(x / .005, 0, 1) + filt(rng.normal(size=len(x)), 180, 1300) * np.exp(-x * 26) * np.clip(x / .006, 0, 1) * 1.1, t0, g); EV.append((t0, why))


air(.28, .26, .3, 250, 1500, .10, "bag peeks up")
air(WORLD, .3, .55, 220, 2600, .26, "first ripple opens the sky")
for i, f in enumerate(FALLS): thud(f - .02, .30, f"tile {i + 1} lands in the bag", 74 + i * 5)
n = int(.46 * SR); x = np.arange(n) / SR; rate = 62 + 60 * x / .46      # zip: fine grains of noise, speeding up a little
add(fx, filt(rng.normal(size=n), 1500, 5200) * (.35 + .65 * np.clip(np.sin(2 * np.pi * np.cumsum(rate) / SR), 0, 1) ** 2) * np.sin(np.pi * x / .46) ** .6, ZIP + .02, .085, .15); EV.append((ZIP, "zip closes"))
air(OUT, .24, .5, 220, 2400, .20, "second ripple clears the frame")


def save(name, x):
    with wave.open(name, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def meas(name):
    s = subprocess.run(["ffmpeg", "-hide_banner", "-i", name, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(\S+) LUFS", s)[-1]), float(re.findall(r"Peak:\s+(\S+) dBFS", s)[-1])


def limit(x, ceil):
    w = 288; r = np.minimum(1, ceil / np.maximum(np.abs(x).max(1), 1e-9)); m = np.lib.stride_tricks.sliding_window_view(np.pad(r, w, constant_values=1), 2 * w + 1).min(1)
    k = np.hanning(2 * w + 1); return x * np.convolve(np.pad(m, w, mode="edge"), k / k.sum(), "valid")[:, None]


mus = bed + low + fin; G = 1.
for _ in range(4):
    mix = limit((mus + fx) * G, 10 ** (-2.6 / 20)); save("mix.wav", mix); I, P = meas("mix.wav"); G *= 10 ** ((-16 - I) / 20)
print("mix LUFS %.1f, peak %.1f dBFS" % (I, P)); print("\n".join(f"{t:6.2f}  {w}" for t, w in sorted(EV)))
m = mix.mean(1)
print("below 120 Hz per second (dBFS):", [round(float(20 * np.log10(np.sqrt((filt(m, 0, 120)[i * SR:(i + 1) * SR] ** 2).mean()) + 1e-6)), 1) for i in range(18)])
