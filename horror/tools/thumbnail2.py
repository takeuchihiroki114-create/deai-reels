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


def draw_line(base, items, font_path, size, y, pos):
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
    for (ch, col, sc), w in zip(items, widths):
        f = fonts[sc]
        yy = y + (size - round(size * sc)) * 0.92        # 小さい字は下にそろえる
        stroke = max(4, round(size * sc * 0.07))
        sd.text((x + 6, yy + 8), ch, font=f, fill=(0, 0, 0, 230), stroke_width=stroke + 4, stroke_fill=(0, 0, 0, 230))
        ld.text((x, yy), ch, font=f, fill=col + (255,), stroke_width=stroke, stroke_fill=(10, 10, 10, 255))
        x += w
    shadow = shadow.filter(ImageFilter.GaussianBlur(10))
    base.alpha_composite(shadow)
    base.alpha_composite(layer)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("out")
    ap.add_argument("--line", action="append", required=True)
    ap.add_argument("--size", type=int, default=150)
    ap.add_argument("--pos", default="left", choices=["left", "center", "right"])
    ap.add_argument("--top", type=float, default=0.12, help="1行目の高さ（画面の割合）")
    ap.add_argument("--font", default="KaiseiTokumin-ExtraBold.ttf")
    a = ap.parse_args()
    base = background(a.image).convert("RGBA")
    y = H * a.top
    for i, spec in enumerate(a.line):
        size = a.size if i == 0 else round(a.size * 1.05)
        draw_line(base, runs(spec), ROOT / "fonts" / a.font, size, y, a.pos)
        y += size * 1.12
    base.convert("RGB").save(a.out)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
