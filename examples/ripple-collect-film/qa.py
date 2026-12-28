"""Read a finished film back: qa.py film.mp4 -> work/qa_*.jpg sheets, still stretches, brightest jump list, first and last frame."""
import subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
src = sys.argv[1]
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vf", "scale=540:540:in_color_matrix=bt709,format=rgb24", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, 540, 540, 3); print("frames", len(fr))
def sheet(name, idx, cols, px):
    o = Image.new("RGB", (cols * px, -(-len(idx) // cols) * px))
    for k, i in enumerate(idx):
        im = Image.fromarray(fr[i]).resize((px, px), Image.LANCZOS); d = ImageDraw.Draw(im); d.rectangle((0, 0, 84, 15), fill="black"); d.text((4, 2), f"{i / 30:.2f}s #{i}", fill="yellow"); o.paste(im, (k % cols * px, k // cols * px))
    o.save(f"work/qa_{name}.jpg", quality=88)
sheet("all", list(range(0, len(fr), 14)), 8, 270)
sheet("ring1", list(range(112, 142)), 6, 360)
sheet("ring2", list(range(367, 397)), 6, 360)
sheet("falls", [i for f in (7.5, 8.0, 8.5, 9.0) for i in range(round(f * 30) - 7, round(f * 30) + 2)], 9, 240)
d = [float(np.abs(fr[i, ::3, ::3].astype(int) - fr[i - 1, ::3, ::3]).mean()) for i in range(1, len(fr))]
print("biggest changes", sorted(((round(v, 1), round((i + 1) / 30, 2)) for i, v in enumerate(d)), reverse=True)[:8])
run = 0; still = []
for i, v in enumerate(d + [9]):
    if v < .05: run += 1
    else:
        if run > 9: still.append((round((i - run) / 30, 2), round(i / 30, 2)))
        run = 0
print("still for over 0.3 s", still)
