"""Closed and open bag on one shared canvas, so nothing jumps when one replaces the other. Cutting and placing only.
1) the open picture is laid over the closed one (matched on the pocket, straps and stitches); 2) below the pocket's top edge both use the closed picture;
3) the open bag is cut along its front zip into a back and a front layer, so things can fall in between; 4) three helper cuts let the front rim travel down when it opens."""
import cv2
import numpy as np
from clean import D, clean

A, O = clean("bag-closed", 20, hole=True), clean("bag-open", 20, hole=True)
g = [cv2.cvtColor(x[..., :3], cv2.COLOR_BGR2GRAY) for x in (A, O)]
sift = cv2.SIFT_create(6000)
m = [np.where(x[..., 3] > 0, 255, 0).astype(np.uint8) for x in (A, O)]
for x in m:
    x[:int(x.shape[0] * .53)] = 0                                      # only the lower half is the same in both
ka, da = sift.detectAndCompute(g[0], m[0])
ko, do = sift.detectAndCompute(g[1], m[1])
good = [p for p, q in cv2.BFMatcher().knnMatch(do, da, k=2) if p.distance < .75 * q.distance]
src, dst = (np.float32([k[i].pt for i in ids]) for k, ids in ((ko, [p.queryIdx for p in good]), (ka, [p.trainIdx for p in good])))
M, inl = cv2.estimateAffine2D(src, dst, ransacReprojThreshold=5)
err = np.linalg.norm((src @ M[:, :2].T + M[:, 2]) - dst, axis=1)[inl[:, 0] > 0]
print(f"matched {int(inl.sum())} of {len(good)} points, off by {err.mean():.1f} px on average; scale {np.linalg.norm(M[:, 0]):.3f} x {np.linalg.norm(M[:, 1]):.3f}, shift {M[:, 2].round(1)}")
h, w = A.shape[:2]
pre = lambda x: np.dstack([x[..., :3].astype(np.float32) * (x[..., 3:] / 255.), x[..., 3].astype(np.float32)])
Ap, Op = pre(A), cv2.warpAffine(pre(O), M, (w, h), flags=cv2.INTER_CUBIC, borderValue=(0, 0, 0, 0)).clip(0, 255)
y0 = int(h * .53)                                                       # seam: across the pocket top and the straps
print("difference below the seam", round(float(np.abs(Ap[y0 + 60:] - Op[y0 + 60:]).mean()), 2), "of 255")
f = np.clip((np.arange(h) - y0) / 50., 0, 1)[:, None, None]
P = Ap * f + Op * (1 - f)
dark = ((P[..., :3].max(2) < 100) & (P[..., 3] > 250)).astype(np.uint8)
dark[y0:] = 0
k, lab, st, _ = cv2.connectedComponentsWithStats(dark, connectivity=4)
i = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
mouth = lab == i
x0, x1 = st[i, cv2.CC_STAT_LEFT], st[i, cv2.CC_STAT_LEFT] + st[i, cv2.CC_STAT_WIDTH]
low = np.array([np.nonzero(mouth[:, x])[0].max() if x0 <= x < x1 else -1 for x in range(w)])
rim = low.copy().astype(float)
smooth = np.array([np.max(low[max(0, x - 14):x + 15]) if x0 <= x < x1 else 0 for x in range(w)], float)
mid = (x0 + x1) // 2
for x in range(w):                                                      # near the two ends of the zip the mouth is only its upper corner: keep the front curve going outwards
    if x < x0 + 25: rim[x] = low[x0 + 25:x0 + 60].max()
    elif x >= x1 - 25: rim[x] = low[x1 - 60:x1 - 25].max()
front = (np.arange(h)[:, None] > rim[None, :]).astype(np.float32)
front = cv2.GaussianBlur(front, (0, 0), .8)[..., None]
print("mouth", x0, x1, "front rim: left", rim[x0 + 30], "middle", smooth[mid], "right", rim[x1 - 30], "canvas", (w, h))
# three helper cuts for the opening itself: what lies below the front rim, the rim alone (it travels down), and where the moving front may show
Y = np.arange(h)[:, None]
below = front * 255
even = np.convolve(np.pad(rim, 40, mode='edge'), np.ones(81) / 81, 'valid')              # the rim without its teeth
rimcut = front * np.clip((even[None, :] + 112 - Y) / 80., 0, 1)[..., None].astype(np.float32)
zone = cv2.dilate(mouth.astype(np.float32), np.ones((3, 3), np.uint8))
band = ((np.arange(w)[None, :] > x0 + 4) & (np.arange(w)[None, :] < x1 - 4) & (Y > rim[None, :] - 30)) * np.clip((even[None, :] + 100 - Y) / 40., 0, 1)
zone = cv2.GaussianBlur(np.maximum(zone, band).astype(np.float32), (0, 0), .8)[..., None]
white = lambda a: np.dstack([a, a, a, a])                               # premultiplied white
ys, xs = np.nonzero((Ap[..., 3] > 0) | (P[..., 3] > 0))
cx = (np.nonzero(Ap[int(h * .8), :, 3])[0][[0, -1]]).mean()             # the bag's own middle
half = int(max(cx - xs.min(), xs.max() - cx)) + 3
b = (int(cx) - half, ys.min() - 2, int(cx) + half, ys.max() + 3)
for name, img in (("bag-closed", Ap), ("bag-open-back", P), ("bag-open-front", P * front), ("bag-open", P), ("bag-below", white(below)), ("bag-rim", P * rimcut), ("bag-zone", white(zone * 255))):
    a = img[..., 3:]
    out = np.dstack([np.where(a > 0, img[..., :3] / np.maximum(a / 255., 1e-3), 0).clip(0, 255), a]).round().astype(np.uint8)
    c = cv2.copyMakeBorder(out, 0, 0, 200, 200, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))[b[1]:b[3], b[0] + 200:b[2] + 200]
    cv2.imwrite(str(D / "cut" / f"{name}.png"), c)
print("shared size", c.shape[1], c.shape[0], "travel of the rim", int(smooth[mid] - np.nonzero(mouth[:, mid])[0].min()))
