"""See-through check of cut-out pictures: edges.py out.jpg <name...> (from assets/cut). Each picture on white, near black and magenta, plus a 3x piece of its edge.
Prints half-clear share, holes in the body and loose bits outside it."""
import sys
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

D = Path(__file__).resolve().parent / "assets/cut"
rows = []
for n in sys.argv[2:]:
    im = Image.open(D / f"{n}.png").convert("RGBA")
    a = np.asarray(im)[..., 3]
    solid = (a > 128).astype(np.uint8)
    k, _, st, _ = cv2.connectedComponentsWithStats(solid)
    bits = sorted(st[1:, cv2.CC_STAT_AREA].tolist())[::-1]
    h, lab, sh, _ = cv2.connectedComponentsWithStats(np.pad(1 - solid, 1, constant_values=1), connectivity=4)
    holes = [int(sh[i, cv2.CC_STAT_AREA]) for i in range(1, h) if i != lab[0, 0]]
    print(f"{n}: {im.size} half-clear {100 * ((a > 8) & (a < 247)).mean():.2f}%, holes {holes[:6]}, loose bits {bits[1:6]}")
    ys, xs = np.nonzero(solid)
    cy = int(ys.min() + (ys.max() - ys.min()) * .3)
    cx = int(xs[ys == cy].min())
    row = Image.new("RGB", (4 * 420, 420))
    for i, bg in enumerate(("white", "#0a0a0c", "#ff00ff", "#0a0a0c")):
        b = Image.new("RGBA", im.size, bg)
        b.alpha_composite(im)
        if i == 3:
            b = b.crop((cx - 40, cy - 70, cx + 100, cy + 70)).resize((420, 420), Image.NEAREST)
        b.thumbnail((420, 420))
        row.paste(b.convert("RGB"), (i * 420 + (420 - b.width) // 2, (420 - b.height) // 2))
    rows.append(row)
o = Image.new("RGB", (1680, 420 * len(rows)))
for i, r in enumerate(rows):
    o.paste(r, (0, 420 * i))
o.save(sys.argv[1], quality=90)
