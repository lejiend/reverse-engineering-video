"""Closed and open bag on one shared canvas, so nothing jumps when one replaces the other. Cutting and placing only.
1) the open picture is laid over the closed one (matched on the pocket, straps and stitches); 2) below the pocket's top edge both use the closed picture;
3) the open bag is cut along its front zip into a back and a front layer, so things can fall in between; 4) three helper cuts let the front rim travel down when it opens."""
import cv2
import numpy as np
from clean import D, clean
OUT = D.parent / "assets/cut"
OUT.mkdir(parents=True, exist_ok=True)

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
# one zip pull. The pull is lifted off both pictures; the bag under it is the bag's own other side, mirrored.
def mirror(img, y1, y2, x1, name):
    a = img[..., 3]
    row = [np.nonzero(a[y] > 128)[0][[0, -1]] for y in range(int(h * .24), int(h * .32))]
    ax = np.median([r.mean() for r in row])                              # the bag's middle, above the pull
    best = min(((np.abs(img[y1 - 90:y1 - 10, x1:w - 12].astype(np.float32) - cv2.warpAffine(img, np.float32([[-1, 0, 2 * ax + dx], [0, 1, dy]]), (w, h))[y1 - 90:y1 - 10, x1:w - 12]).mean(), dx, dy) for dx in range(-14, 15, 2) for dy in range(-10, 11, 2)))
    mir = cv2.warpAffine(img, np.float32([[-1, 0, 2 * ax + best[1]], [0, 1, best[2]]]), (w, h))
    k = np.zeros((h, w), np.float32); k[y1:y2, x1:] = 1; k = cv2.GaussianBlur(k, (0, 0), 7)
    if name == 'closed':                                                # wide, slow join on the smooth cloth, so no line shows
        r2 = np.zeros((h, w), np.float32); r2[y1:y2] = 1; k = cv2.GaussianBlur(r2, (0, 0), 7) * np.clip((np.arange(w) - (x1 - 85)) / 95., 0, 1)[None, :]
    k = k[..., None]
    print(name, "mirror axis %.0f, best fit %.1f of 255 at shift %s" % (ax, best[0], best[1:]))
    return img * (1 - k) + mir * k
hsv = cv2.cvtColor(A[..., :3], cv2.COLOR_BGR2HSV)
teal = ((hsv[..., 0] > 78) & (hsv[..., 0] < 94) & (hsv[..., 1] > 120) & (hsv[..., 2] > 120)).astype(np.uint8); teal[:int(h * .3)] = 0; teal[int(h * .55):] = 0; teal[:, :int(w * .7)] = 0
kk, ll, ss, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(teal, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)), connectivity=8)
j = 1 + int(np.argmax(ss[1:, cv2.CC_STAT_AREA])); tx, ty, tw, th = ss[j, :4]; print("closed pull", tx, ty, tw, th)
tealo = lambda x: cv2.inRange(cv2.cvtColor(x[..., :3].clip(0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV), (78, 120, 120), (94, 255, 255))
to = tealo(P); to[:int(h * .3)] = 0; to[int(h * .55):] = 0; to[:, :int(w * .7)] = 0
kk, lo, so, _ = cv2.connectedComponentsWithStats(to, connectivity=8); jo = 1 + int(np.argmax(so[1:, cv2.CC_STAT_AREA])); ox, oy = so[jo, :2]; print("open pull", so[jo])
Aold = Ap.copy()
Ap = mirror(Ap, ty - 62, ty + th + 26, int(w * .74), "closed"); P = mirror(P, oy - 50, oy + so[jo, 3] + 12, int(w * .74), "open")
PULL = (Aold, tx, ty, tw, th, ox - tx, oy + so[jo, 3] - ty - th)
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
    cv2.imwrite(str(OUT / f"{name}.png"), c)
print("shared size", c.shape[1], c.shape[0], "travel of the rim", int(smooth[mid] - np.nonzero(mouth[:, mid])[0].min()))
np.save(OUT.parent / "pull.npy", np.array([tx, ty, tw, th, PULL[5], PULL[6], b[0], b[1]]))
cv2.imwrite(str(OUT.parent / "pull-area.png"), cv2.copyMakeBorder(Aold.clip(0,255).astype(np.uint8), 0, 0, 200, 200, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))[ty - 90:ty + th + 40, tx - 70 + 200:tx + tw + 70 + 200])
# the pull itself: slider and tag, with the sticker's white edge as a second picture that goes behind the bag
q = Aold[ty - 90:ty + th + 40, tx - 70:tx + tw + 70]
m = teal[ty - 90:ty + th + 40, tx - 70:tx + tw + 70].copy()
con, _ = cv2.findContours(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
m[:] = 0; cv2.drawContours(m, [max(con, key=cv2.contourArea)], -1, 1, -1)
m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
g3 = q[..., :3].clip(0, 255).astype(np.uint8); gc = np.full(m.shape, cv2.GC_BGD, np.uint8)
poly = np.array([(58, 66), (72, 54), (92, 55), (106, 74), (118, 94), (118, 122), (96, 130), (74, 128), (62, 108)], np.int32)
cv2.fillPoly(gc, [poly], cv2.GC_PR_FGD); core = np.array([(70, 70), (84, 64), (98, 80), (108, 100), (104, 112), (78, 112)], np.int32); cv2.fillPoly(gc, [core], cv2.GC_FGD)
cv2.grabCut(g3, gc, None, np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_MASK)
m = np.maximum(m, ((gc == 1) | (gc == 3)).astype(np.uint8)); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
a = cv2.GaussianBlur(m.astype(np.float32), (0, 0), .8)[..., None] * 255
cv2.imwrite(str(OUT / "zip-pull.png"), np.dstack([q[..., :3].clip(0, 255), a]).round().astype(np.uint8))
e = cv2.GaussianBlur(cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41))).astype(np.float32), (0, 0), .9)[..., None] * 255
cv2.imwrite(str(OUT / "zip-pull-edge.png"), np.dstack([e * 0 + 255, e * 0 + 255, e * 0 + 255, e]).round().astype(np.uint8))
print("PULL x,y,w,h on the shared canvas:", tx - 70 - b[0], ty - 90 - b[1], q.shape[1], q.shape[0], "travels", PULL[5:])
bg = np.full((q.shape[0], q.shape[1], 3), (60, 60, 200), np.float32); t = np.hstack([bg * (1 - a / 255) + q[..., :3] * (a / 255), bg * (1 - e / 255) + e])
cv2.imwrite(str(OUT.parent / "pull-check.png"), cv2.resize(t, None, fx=3, fy=3))
