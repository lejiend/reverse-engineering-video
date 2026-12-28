"""Contact sheet of stills or of a finished video. sheet.py out.jpg <columns> <tile px> <file.jpg ...> | sheet.py out.jpg <columns> <tile px> <video.mp4> <t,t,...>"""
import re, subprocess, sys
from PIL import Image, ImageDraw
out, cols, px, src = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:]
ims = []
if src[0].endswith(".mp4"):
    for t in src[1].split(","):
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", t, "-i", src[0], "-frames:v", "1", "-vf", "scale=in_color_matrix=bt709,format=rgb24", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
        ims.append((t, Image.frombytes("RGB", (1080, 1080), r)))
else:
    ims = [(re.sub(r".*_|\.jpg", "", f), Image.open(f)) for f in sorted(src, key=lambda f: float(re.sub(r".*_|\.jpg", "", f)))]
o = Image.new("RGB", (cols * px, -(-len(ims) // cols) * px))
for i, (n, im) in enumerate(ims):
    im = im.convert("RGB").resize((px, px), Image.LANCZOS)
    d = ImageDraw.Draw(im); d.rectangle((0, 0, 58, 15), fill="black"); d.text((4, 2), n + " s", fill="yellow")
    o.paste(im, (i % cols * px, i // cols * px))
o.save(out, quality=90)
