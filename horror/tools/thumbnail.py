"""サムネイル（1280x720）：色かぶりした不気味な写真＋かすれた赤い極太明朝＋黄色の小見出し

使い方:
  python3 tools/thumbnail.py <画像> <出力png> --main 真上 [--sub "空き部屋から、毎晩足音がする"]
         [--layout split|center] [--tint purple|blue|green|none]

  split  : 大きな文字を左右に分けて置き、真ん中に写真を見せる（2文字向き）
  center : 大きな文字を中央に1行で置く（1〜3文字向き）
"""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

W, H = 1280, 720
ROOT = Path(__file__).resolve().parent.parent
MAIN_FONT = ROOT / "fonts/YujiBoku-Regular.ttf"  # 筆文字。明朝にするなら --font ShipporiMinchoB1-ExtraBold.ttf
SUB_FONT = ROOT / "fonts/DelaGothicOne-Regular.ttf"
TINTS = {  # 影の色, 明るい部分の色
    "purple": ((25, 0, 35), (235, 120, 255)),
    "blue": ((0, 8, 30), (140, 190, 255)),
    "green": ((0, 22, 12), (170, 255, 190)),
}
RED = (205, 18, 18)
YELLOW = (255, 222, 40)
rng = np.random.default_rng(11)


def cover(im):
    s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    l, t = (im.width - W) // 2, (im.height - H) // 2
    return im.crop((l, t, l + W, t + H))


def background(path, tint):
    im = cover(Image.open(path).convert("RGB"))
    im = ImageEnhance.Contrast(im).enhance(1.5)
    a = np.asarray(im).astype(np.float32) / 255
    if tint in TINTS:
        lo, hi = (np.array(c, np.float32) / 255 for c in TINTS[tint])
        lum = (a @ np.array([0.3, 0.59, 0.11], np.float32))[..., None] ** 0.8
        a = 0.25 * a + 0.75 * (lo + (hi - lo) * lum)
    # 横に流れるノイズ（ところどころの行をずらして明るくする）
    for _ in range(14):
        y = rng.integers(0, H)
        h = rng.integers(2, 10)
        a[y:y + h] = np.roll(a[y:y + h], rng.integers(-60, 60), axis=1) * rng.uniform(1.1, 1.6)
    # 四すみを暗く
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    a *= np.clip(1.2 - 0.6 * d, 0.15, 1)[..., None]
    return Image.fromarray((a.clip(0, 1) * 255).astype(np.uint8))


def distress(mask):
    """文字のマスクに、かすれ・欠けを入れる"""
    m = np.asarray(mask).astype(np.float32) / 255
    noise = rng.random((H // 3, W // 3)).astype(np.float32)
    noise = np.asarray(Image.fromarray((noise * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)) / 255
    holes = (noise > 0.74).astype(np.float32)
    specks = (rng.random((H, W)) > 0.97).astype(np.float32)
    holes = np.maximum(holes, specks)
    holes = np.asarray(Image.fromarray((holes * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))) / 255
    return Image.fromarray((m * (1 - 0.85 * holes) * 255).clip(0, 255).astype(np.uint8))


def add_drips(mask, count=9):
    """文字の下のふちから、血がたれたような線をのばす"""
    m = np.asarray(mask) > 128
    edge = m[:-4] & ~m[4:]          # すぐ下が空いている＝下のふち
    ys, xs = np.nonzero(edge)
    if len(xs) == 0:
        return mask
    d = ImageDraw.Draw(mask)
    used = []
    for i in rng.permutation(len(xs)):
        x, y = int(xs[i]), int(ys[i])
        if any(abs(x - u) < 40 for u in used) or y > H * 0.9:
            continue
        used.append(x)
        w = int(rng.uniform(7, 15))
        L = int(rng.uniform(30, 120))
        d.rounded_rectangle((x - w // 2, y - 2, x + w // 2, y + L), radius=w // 2, fill=255)
        d.ellipse((x - w * 0.8, y + L - w * 0.9, x + w * 0.8, y + L + w * 0.7), fill=255)
        if len(used) >= count:
            break
    return mask


def big_text(canvas, chars, layout):
    mask = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(mask)

    def fit(text, max_w, max_h):
        size = 1000
        f = ImageFont.truetype(str(MAIN_FONT), size)
        l, t, r, b = d.textbbox((0, 0), text, font=f)
        sc = min(max_w / (r - l), max_h / (b - t))
        f = ImageFont.truetype(str(MAIN_FONT), int(size * sc))
        return f, d.textbbox((0, 0), text, font=f)

    pos = []
    if layout == "split" and len(chars) >= 2:
        k = len(chars) // 2
        for text, side in ((chars[:k], "L"), (chars[k:], "R")):
            font, (l, t, r, b) = fit(text, W * 0.44, H * 0.74)
            x = W * 0.015 - l if side == "L" else W * 0.985 - r
            pos.append((text, (x, H * 0.97 - b), font))
    else:
        font, (l, t, r, b) = fit(chars, W * 0.9, H * 0.66)
        pos.append((chars, ((W - (r - l)) / 2 - l, H * 0.58 - (t + b) / 2), font))
    for text, xy, font in pos:
        d.text(xy, text, font=font, fill=255)
    mask = add_drips(mask)
    fill = distress(mask)
    outline = mask.filter(ImageFilter.MaxFilter(7))
    # 黒い影 → 赤いにじみ → 細い黒フチ → かすれた赤
    shadow = outline.filter(ImageFilter.GaussianBlur(14))
    canvas.paste(Image.new("RGB", (W, H), (0, 0, 0)), (12, 14), shadow)
    glow = outline.filter(ImageFilter.GaussianBlur(26))
    canvas.paste(Image.new("RGB", (W, H), (150, 0, 0)), (0, 0), glow.point(lambda v: int(v * 0.7)))
    canvas.paste(Image.new("RGB", (W, H), (10, 0, 0)), (0, 0), outline)
    canvas.paste(Image.new("RGB", (W, H), RED), (0, 0), fill)


def sub_text(canvas, text):
    d = ImageDraw.Draw(canvas)
    size = 64
    font = ImageFont.truetype(str(SUB_FONT), size)
    while d.textlength(text, font=font) > W * 0.9 and size > 30:
        size -= 2
        font = ImageFont.truetype(str(SUB_FONT), size)
    x = (W - d.textlength(text, font=font)) / 2
    d.text((x + 4, 26), text, font=font, fill=(0, 0, 0), stroke_width=9, stroke_fill=(0, 0, 0))
    d.text((x, 22), text, font=font, fill=YELLOW, stroke_width=7, stroke_fill=(0, 0, 0))


def grain(canvas, amount=16):
    a = np.asarray(canvas).astype(np.int16)
    a += rng.normal(0, amount, (H, W))[..., None].astype(np.int16)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("out")
    ap.add_argument("--main", required=True)
    ap.add_argument("--sub")
    ap.add_argument("--layout", default="split", choices=["split", "center"])
    ap.add_argument("--tint", default="purple", choices=[*TINTS, "none"])
    ap.add_argument("--font", help="大きな文字のフォント（fonts/ 内のファイル名）")
    a = ap.parse_args()
    if a.font:
        global MAIN_FONT
        MAIN_FONT = ROOT / "fonts" / a.font
    im = background(a.image, a.tint)
    big_text(im, a.main, a.layout)
    if a.sub:
        sub_text(im, a.sub)
    im = grain(im)
    im = ImageEnhance.Contrast(im).enhance(1.1)
    im.save(a.out)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
