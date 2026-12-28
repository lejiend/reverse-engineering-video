"""The mix: one music bed and five effects made with ElevenLabs (sounds/*.mp3, one take each), placed and levelled here. Writes work/mix.wav.
The music came back with its deep hits from 8.0 s instead of 4.0 s, so it is cut on its own half-second grid (120 beats a minute):
film 0 to 3.72 = music 0 to 3.72 | film 4 to 12 = music 8 to 16 | film 12 to 12.35 = music 12 | film 12.5 to 16 = music 4.5 to 8 (soft part) | film 16 to the end = music 16 (last chord)."""
import os, re, subprocess, wave
import numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SR = 48000; END = 18.5; N = int(END * SR); T = np.arange(N) / SR
db = lambda v: 20 * np.log10(np.maximum(v, 1e-7)); lin = lambda d: 10 ** (d / 20)


def load(n): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f"sounds/{n}.mp3", "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"], capture_output=True).stdout, np.float32).reshape(-1, 2).astype(float)
def fade(x, a, b): n = len(x); i = np.arange(n) / SR; return x * (np.clip(i / a, 0, 1) * np.clip((n / SR - i) / b, 0, 1))[:, None]
def env(x, ms=20): return np.sqrt(np.convolve((x ** 2).mean(1), np.ones(int(ms * SR / 1000)) / int(ms * SR / 1000), "same"))
def put(b, x, t):
    i = int(round(t * SR)); j = max(0, -i); x = x[j:]; i = max(i, 0); x = x[:N - i]; b[i:i + len(x)] += x


M = load("1-music"); mus = np.zeros((N, 2))
def seg(film, a, b, g, i=.006, o=.02): put(mus, fade(M[int(a * SR):int(b * SR)], i, o) * lin(g), film)
seg(0, 0, 3.86, 3.0, .02, .18)                                             # soft opening, gone before the change
seg(4.0, 8.0, 16.0, 0); seg(12.0, 12.0, 12.36, 0, .004, .16)               # the deep part arrives with the new world
seg(12.5, 4.5, 8.0, 3.0, .01, .06); seg(16.0, 16.0, 18.5, 1.0, .006, 1.1)  # thinner page, then the last chord
fx = np.zeros((N, 2)); EV = []
def level(x, d): return x * lin(d - db(env(x, 60).max()))                    # loudest 60 ms at d dB
def item(n, a, b, cue, d, why, at_peak=True, i=.01, o=.06):
    x = level(fade(load(n)[int(a * SR):int(b * SR)], i, o), d); p = env(x, 60 if at_peak == "slow" else 12).argmax() / SR if at_peak else 0
    put(fx, x, cue - p); EV.append((cue, why, round(d, 1)))
item("2-bag-up", .16, .82, .30, -27, "bag peeks up", True, .06, .12)
item("3-ripple-1", .15, 1.25, 4.0, -20, "first ripple opens the sky", "slow", .1, .35)
for f, (a, b), d in zip((7.5, 8.0, 8.5, 9.0), ((.135, .352), (.342, .76), (2.53, 2.95), (2.31, 2.55)), (-18.5, -19, -19, -17)): item("4-landings", a, b, f, d, "tile lands in the bag", True, .004, .05)
item("5-zip", .13, .70, 9.34, -23, "zip closes", False, .02, .05)
item("6-ripple-2", .30, 1.05, 12.5, -23, "second ripple clears the page", "slow", .08, .22)


def save(name, x):
    with wave.open(name, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())
def meas(name):
    s = subprocess.run(["ffmpeg", "-hide_banner", "-i", name, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(\S+) LUFS", s)[-1]), float(re.findall(r"Peak:\s+(\S+) dBFS", s)[-1])
def limit(x, ceil):
    w = 288; r = np.minimum(1, ceil / np.maximum(np.abs(x).max(1), 1e-9)); m = np.lib.stride_tricks.sliding_window_view(np.pad(r, w, constant_values=1), 2 * w + 1).min(1)
    k = np.hanning(2 * w + 1); return x * np.convolve(np.pad(m, w, mode="edge"), k / k.sum(), "valid")[:, None], m.min()


os.makedirs("work", exist_ok=True); G = 1.
for _ in range(6):
    mix, red = limit((mus + fx) * G, lin(-2.2)); save("work/mix.wav", mix); I, P = meas("work/mix.wav"); G *= lin(-15 - I)
print("mix %.1f LUFS, true peak %.1f dBFS, limiter takes at most %.1f dB" % (I, P, -db(red)))
for t, w, d in sorted(EV):
    i = slice(int((t - .15) * SR) if t > .2 else 0, int((t + .3) * SR)); print(f"{t:6.2f}  {w:32s} effect {db(env(fx[i], 60).max()):6.1f}  music there {db(env(mus[i], 60).max()):6.1f}")
m = mix.mean(1); F = np.fft.rfft(m); F[np.fft.rfftfreq(N, 1 / SR) > 120] = 0; L = np.fft.irfft(F, N); s = lambda x: [round(float(db(np.sqrt((x[int(i * SR / 2):int((i + 1) * SR / 2)] ** 2).mean())))) for i in range(37)]
print("each half second:", s(m)); print("below 120 Hz:   ", s(L))
