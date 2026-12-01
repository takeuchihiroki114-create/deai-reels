"""サムネイル（1280x720）：不気味な写真＋赤い極太文字＋黒フチ＋ざらつき
使い方: python3 tools/thumbnail.py <画像> <出力png> <1行目> [2行目]"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

W, H = 1280, 720
FONT = "fonts/DelaGothicOne-Regular.ttf"
src, dst, *lines = sys.argv[1:]

im = Image.open(src).convert("RGB")
s = max(W / im.width, H / im.height)
im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
l, t = (im.width - W) // 2, (im.height - H) // 2
im = im.crop((l, t, l + W, t + H))
im = ImageEnhance.Color(im).enhance(0.35)
im = ImageEnhance.Contrast(im).enhance(1.6)
im = ImageEnhance.Brightness(im).enhance(0.75)

# 四すみを暗く
yy, xx = np.mgrid[0:H, 0:W]
d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
a = np.asarray(im).astype(np.float32) * np.clip(1.15 - 0.55 * d, 0.2, 1)[..., None]
im = Image.fromarray(a.clip(0, 255).astype(np.uint8))

draw = ImageDraw.Draw(im)
n = len(lines)
size = int(min(H * 0.82 / n, W * 0.92 / max(len(x) for x in lines)))
font = ImageFont.truetype(FONT, size)
gap = int(size * 0.05)
total = n * size + (n - 1) * gap
y = (H - total) // 2 - int(size * 0.08)
for line in lines:
    w = draw.textlength(line, font=font)
    x = (W - w) / 2
    # 影（ずらした黒）→ 黒フチ付きの赤
    draw.text((x + 10, y + 12), line, font=font, fill=(0, 0, 0))
    draw.text((x, y), line, font=font, fill=(214, 10, 10), stroke_width=max(8, size // 14), stroke_fill=(0, 0, 0))
    y += size + gap

# ざらつき
arr = np.asarray(im).astype(np.int16)
arr += np.random.default_rng(3).normal(0, 14, arr.shape[:2])[..., None].astype(np.int16)
im = Image.fromarray(arr.clip(0, 255).astype(np.uint8)).filter(ImageFilter.SMOOTH_MORE)
im.save(dst)
print("wrote", dst)
