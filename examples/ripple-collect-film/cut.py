"""All cut-outs in one go: cut.py -> assets/cut/. The two bag states are laid over each other by align.py; the other stickers get one even white border;
sparkle and front-wave have no border and keep their own edge. Masking only, nothing is redrawn."""
import runpy
import cv2
from clean import D, clean, trim

(D / "cut").mkdir(exist_ok=True)
for name, white in (("tile-1", 222), ("tile-2", 222), ("tile-3", 222), ("tile-4", 222), ("book", 222), ("pencil", 240)):    # 240: the pencil has a near-white band of its own
    cv2.imwrite(str(D / "cut" / f"{name}.png"), trim(clean(name, 20, white)))
im = cv2.imread(str(D / "sparkle.png"), cv2.IMREAD_UNCHANGED)
im[im[..., 3] < 8] = 0
cv2.imwrite(str(D / "cut/sparkle.png"), trim(im))
im = cv2.imread(str(D / "front-wave.png"), cv2.IMREAD_UNCHANGED)
im[im[..., 3] < 128] = 0
cv2.imwrite(str(D / "cut/front-wave.png"), im)
runpy.run_path(str(D.parent / "align.py"))
