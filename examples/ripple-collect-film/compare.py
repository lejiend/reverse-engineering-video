"""design-comparison.jpg: reference frames on top, ours below, same story moments."""
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
H = Path(__file__).resolve().parent; L = H.parent / "work/look"
PAIRS = [(1200, 2.5, "peek"), (2000, 4.0, "ring 1, swap"), (2500, 5.6, "new world"), (4000, 8.4, "collect"),
         (5200, 11.67, "name"), (5600, 12.6, "ring 2"), (6100, 14.5, "ask"), (7800, 18.4, "end card")]
S = 480; sheet = Image.new("RGB", (S * len(PAIRS), S * 2 + 60), "#111"); d = ImageDraw.Draw(sheet)
f = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 22)
for i, (ms, t, name) in enumerate(PAIRS):
    p = H / f"work/cmp_{i}.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t}", "-i", str(H / "film-1x1.mp4"), "-frames:v", "1", "-vf", "scale=in_color_matrix=bt709", str(p)], check=True)
    sheet.paste(Image.open(L / f"full_{ms:05d}.png").convert("RGB").resize((S, S)), (i * S, 30))
    sheet.paste(Image.open(p).convert("RGB").resize((S, S)), (i * S, S + 60)); p.unlink()
    d.text((i * S + 8, 3), f"reference {ms / 1000:.1f} s: {name}", fill="white", font=f); d.text((i * S + 8, S + 33), f"ours {t} s", fill="white", font=f)
sheet.save(H / "design-comparison.jpg", quality=90)
