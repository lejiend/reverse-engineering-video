"""Mask only, nothing is redrawn: clean.py <name> [border px] [white level] [hole]. assets/<name>.png -> assets/cut/<name>.png.
The model's cut-out leaves crumbs outside its white sticker border and a few pin holes inside. Find the coloured object, keep the white border around it to one
even width, clear the rest. Inside the object everything is made solid (the model's colours are right there, only its see-through layer is not) and fully
empty pin holes are closed from their neighbours. hole=True keeps a big opening (a handle loop) open."""
import sys
from pathlib import Path
import cv2
import numpy as np

D = Path(__file__).resolve().parent / "assets"
PAD = 60


def clean(name, border=20., white=222, hole=False):
    im = cv2.imread(str(D / f"{name}.png"), cv2.IMREAD_UNCHANGED)
    im = cv2.copyMakeBorder(im, PAD, PAD, PAD, PAD, cv2.BORDER_CONSTANT, value=(255, 255, 255, 0))
    rgb, a = im[..., :3], im[..., 3]
    body = ((a > 8) & (rgb.min(2) < white)).astype(np.uint8)
    body = cv2.morphologyEx(body, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    k, lab, st, _ = cv2.connectedComponentsWithStats(body)
    body = (lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
    k, lab, st, cen = cv2.connectedComponentsWithStats(1 - body, connectivity=4)
    clear = [i for i in range(1, k) if i == lab[0, 0] or (hole and st[i, cv2.CC_STAT_AREA] > 3000 and cen[i][1] < im.shape[0] * .22)]
    full = 1 - np.isin(lab, clear).astype(np.uint8)
    inside = cv2.erode(full, np.ones((9, 9), np.uint8))
    pins = ((inside > 0) & (a < 2)).astype(np.uint8)
    src = cv2.inpaint(rgb, cv2.dilate(pins, np.ones((3, 3), np.uint8)), 4, cv2.INPAINT_TELEA) if pins.any() else rgb
    dist = cv2.GaussianBlur(cv2.distanceTransform(1 - full, cv2.DIST_L2, cv2.DIST_MASK_PRECISE), (0, 0), 2.2)
    alpha = np.clip(border - dist + .5, 0, 1)
    al = np.where(inside > 0, 1., a / 255.)[..., None]
    solid = src.astype(np.float32) * al + 255 * (1 - al)
    near = cv2.dilate(full, np.ones((5, 5), np.uint8))[..., None]       # keep the model's own soft join between colour and border
    res = np.dstack([np.where(near > 0, solid, 255.), alpha * 255]).round().astype(np.uint8)
    print(f"{name}: object {int(full.sum())} px, made solid {int(((inside > 0) & (a < 250)).sum())} px, pin holes closed {int(pins.sum())} px")
    return res


def trim(res):
    ys, xs = np.nonzero(res[..., 3])
    return res[ys.min() - 2:ys.max() + 3, xs.min() - 2:xs.max() + 3]


if __name__ == "__main__":
    (D / "cut").mkdir(exist_ok=True)
    cv2.imwrite(str(D / "cut" / f"{sys.argv[1]}.png"), trim(clean(sys.argv[1], *(float(x) for x in sys.argv[2:4] if x != "hole"), hole="hole" in sys.argv)))
