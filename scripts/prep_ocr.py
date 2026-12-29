import os, sys
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
os.makedirs(dst, exist_ok=True)
for f in os.listdir(src):
    if not f.endswith('.png') or '_a' in f:
        continue
    im = Image.open(os.path.join(src, f)).convert('RGBA')
    bg = Image.new('RGBA', im.size, 'white')
    bg.alpha_composite(im)
    bg = bg.convert('L').resize((im.width * 3, im.height * 3), Image.LANCZOS)
    pad = Image.new('L', (bg.width + 60, bg.height + 60), 255)
    pad.paste(bg, (30, 30))
    pad.save(os.path.join(dst, f))
