"""Join colour frames and cut-out masks into see-through frames (footage/p)."""
from PIL import Image, ImageFilter
from multiprocessing import Pool
from pathlib import Path
H=Path(__file__).parent/'footage'
def f(n):
    c=Image.open(H/f'c/{n:04d}.jpg').convert('RGB'); m=Image.open(H/f'm/{n:04d}.png').convert('L')
    m=m.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.8)); c.putalpha(m); c.save(H/f'p/{n:04d}.webp',quality=92,method=2)
if __name__=='__main__':
    with Pool(6) as p: p.map(f,range(1,719))
