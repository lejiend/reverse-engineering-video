"""Colour share and softness of the first ripple burst: python3 burst.py <name=picture.jpg> ... (whole frame above the foreground, y < 800)"""
import sys, cv2, numpy as np
def m(f):
    a = cv2.imread(f)[:800]; h, s, v = [x.astype(int) for x in cv2.split(cv2.cvtColor(a, cv2.COLOR_BGR2HSV))]; h = h * 2; n = h.size; w = s < 60
    r = lambda k: round(100 * k.sum() / n, 1); g = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY).astype(np.float32)
    fine = np.abs(g - cv2.GaussianBlur(g, (0, 0), 3)).mean(); gm = np.hypot(cv2.Sobel(g, 5, 1, 0) / 8, cv2.Sobel(g, 5, 0, 1) / 8)
    lab = cv2.cvtColor(cv2.GaussianBlur(a, (0, 0), 4), cv2.COLOR_BGR2LAB).astype(np.float32); c = lab[::4, ::4, 1] - lab[::4, ::4, 1].mean(); p = np.abs(np.fft.fft2(c)) ** 2; ac = np.fft.ifft2(p).real; size = next((i * 4 for i in range(1, 100) if (ac[0, i] + ac[i, 0]) / 2 < ac[0, 0] / 2), 400)
    return dict(pink=r(~w & (h >= 285) & (h < 345)), violet=r(~w & (h >= 245) & (h < 285)), blue=r(~w & (h >= 212) & (h < 245)), cyan=r(~w & (h >= 160) & (h < 212)), white=r(w & (v > 200)), other=r((~w & ((h < 160) | (h >= 345))) | (w & (v <= 200))), fine=round(float(fine), 1), hard_edges=r(gm > 25), patch=size)
for x in sys.argv[1:]:
    k, f = x.split("="); print(k.ljust(8), m(f))
