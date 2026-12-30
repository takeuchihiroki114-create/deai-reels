"""人気の怪談朗読チャンネル風のサムネイル（2026-12-25 オーナー指定の見本に寄せた形）。

- 写真は色を残して、少し暗く・しまった色に（紫の色かぶせ・ざらつきは無し）
- 太い明朝体の大きな文字。白と赤を混ぜ、かなは小さめにして漢字を目立たせる
- 黒い縁どり＋影で、どんな写真の上でもくっきり読める

使い方:
  python3 tools/thumbnail2.py images/x.jpg out.png \
    --line "土地に伝わる:w|禁忌:r" --line "五話:w" [--pos left|center|right] [--top 0.12]
  各行は「文字:色」を | でつなぐ（色 w=白 r=赤）。ひらがな・カタカナは自動で小さめになる。
"""
import argparse
import random
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
W, H = 1280, 720
COLORS = {"w": (245, 245, 240), "r": (214, 24, 24)}
KANA = re.compile(r"[\u3040-\u30ff、。・ー]")


def cover(im):
    s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2
    return im.crop((x, y, x + W, y + H))


def background(path):
    im = cover(Image.open(path).convert("RGB"))
    im = ImageEnhance.Contrast(im).enhance(1.15)
    im = ImageEnhance.Color(im).enhance(0.85)
    im = ImageEnhance.Brightness(im).enhance(0.8)
    # 四すみを暗く
    mask = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(mask)
    d.ellipse((-W * 0.25, -H * 0.3, W * 1.25, H * 1.3), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(160))
    dark = Image.new("RGB", (W, H), (0, 0, 0))
    return Image.composite(im, dark, mask)


def runs(spec):
    """「文字:色|文字:色」を、かなは小さめの (文字, 色, 倍率) に分ける"""
    out = []
    for part in spec.split("|"):
        text, _, col = part.rpartition(":")
        for ch in text:
            scale = 0.68 if KANA.match(ch) else 1.0
            out.append((ch, COLORS[col], scale))
    return out


def draw_line(base, items, font_path, size, y, pos, fx=None):
    fonts = {}
    widths = []
    for ch, _, sc in items:
        f = fonts.setdefault(sc, ImageFont.truetype(str(font_path), round(size * sc)))
        widths.append(f.getlength(ch) - size * 0.02)
    total = sum(widths)
    x = {"left": 50, "center": (W - total) / 2, "right": W - 50 - total}[pos]
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    red = Image.new("L", (W, H), 0)                      # 赤い字だけの形（血のしずく用）
    rng = random.Random(hash(tuple(i[0] for i in items)) & 0xffff)
    for (ch, col, sc), w in zip(items, widths):
        f = fonts[sc]
        yy = y + (size - round(size * sc)) * 0.92        # 小さい字は下にそろえる
        stroke = max(4, round(size * sc * 0.07))
        if fx == "horror":                               # 字を少しずつ傾け、上下にずらす
            g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            gd = ImageDraw.Draw(g)
            gy = yy + rng.uniform(-0.04, 0.04) * size
            gd.text((x, gy), ch, font=f, fill=col + (255,), stroke_width=stroke, stroke_fill=(10, 10, 10, 255))
            cx, cy = x + w / 2, gy + size * sc / 2
            g = g.rotate(rng.uniform(-5, 5), center=(cx, cy), resample=Image.BICUBIC)
            layer.alpha_composite(g)
            sd.text((x + 6, gy + 8), ch, font=f, fill=(0, 0, 0, 230), stroke_width=stroke + 4, stroke_fill=(0, 0, 0, 230))
            if col == COLORS["r"]:
                ImageDraw.Draw(red).text((x, gy), ch, font=f, fill=255)
        else:
            sd.text((x + 6, yy + 8), ch, font=f, fill=(0, 0, 0, 230), stroke_width=stroke + 4, stroke_fill=(0, 0, 0, 230))
            ld.text((x, yy), ch, font=f, fill=col + (255,), stroke_width=stroke, stroke_fill=(10, 10, 10, 255))
        x += w
    shadow = shadow.filter(ImageFilter.GaussianBlur(10))
    base.alpha_composite(shadow)
    if fx == "horror":
        horrorize(base, layer, red, size, rng)
    else:
        base.alpha_composite(layer)


def horrorize(base, layer, red, size, rng):
    """かすれ・血のしずく・赤いにじみを足す"""
    import numpy as np
    a = np.asarray(layer).copy()
    # 赤い字のしずく：字の下の端からたらす
    rm = np.asarray(red) > 128
    drip = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(drip)
    cols = np.where(rm.any(axis=0))[0]
    if len(cols):
        for _ in range(max(4, len(cols) // 60)):
            cx = int(rng.choice(cols))
            ys = np.where(rm[:, cx])[0]
            by = int(ys.max())
            L = rng.uniform(0.12, 0.55) * size
            wd = rng.uniform(0.025, 0.05) * size
            c = (150, 8, 10, 255)
            dd.rounded_rectangle((cx - wd / 2, by - wd, cx + wd / 2, by + L), radius=wd / 2, fill=c)
            dd.ellipse((cx - wd * 0.85, by + L - wd * 0.6, cx + wd * 0.85, by + L + wd * 1.1), fill=c)
    # 赤いにじみ（字の後ろ）
    glow = Image.fromarray(np.asarray(red)).filter(ImageFilter.GaussianBlur(size * 0.12))
    gl = Image.new("RGBA", (W, H), (120, 0, 0, 0))
    gl.putalpha(glow.point(lambda v: int(v * 0.75)))
    base.alpha_composite(gl)
    base.alpha_composite(drip)
    # かすれ：細かい穴と、ひっかき傷
    n = np.random.default_rng(rng.randrange(1 << 30))
    speck = Image.fromarray((n.random((H // 3, W // 3)) * 255).astype("uint8")).resize((W, H), Image.BILINEAR)
    speck = np.asarray(speck.filter(ImageFilter.GaussianBlur(1.2)))
    holes = speck > 205
    scratch = Image.new("L", (W, H), 0)
    sd = ImageDraw.Draw(scratch)
    for _ in range(14):
        x0, y0 = rng.uniform(0, W), rng.uniform(0, H)
        ang = rng.uniform(-0.5, 0.5)
        ln = rng.uniform(80, 260)
        sd.line((x0, y0, x0 + ln, y0 + ln * ang), fill=255, width=rng.choice([2, 3]))
    holes |= np.asarray(scratch) > 0
    a[..., 3] = np.where(holes, (a[..., 3] * 0.15).astype("uint8"), a[..., 3])
    # 白い字は少しよごす
    tone = (0.82 + 0.18 * speck / 255.0)[..., None]
    a[..., :3] = (a[..., :3] * tone).astype("uint8")
    base.alpha_composite(Image.fromarray(a))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("out")
    ap.add_argument("--line", action="append", required=True)
    ap.add_argument("--size", type=int, default=150)
    ap.add_argument("--pos", default="left", choices=["left", "center", "right"])
    ap.add_argument("--top", type=float, default=0.12, help="1行目の高さ（画面の割合）")
    ap.add_argument("--font", default="ZenAntique-Regular.ttf")
    ap.add_argument("--fx", default="horror", choices=["horror", "none"], help="horror: かすれ・血のしずく・赤いにじみ・字の傾き")
    a = ap.parse_args()
    base = background(a.image).convert("RGBA")
    y = H * a.top
    for i, spec in enumerate(a.line):
        size = a.size if i == 0 else round(a.size * 1.05)
        draw_line(base, runs(spec), ROOT / "fonts" / a.font, size, y, a.pos, a.fx)
        y += size * 1.12
    base.convert("RGB").save(a.out)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
