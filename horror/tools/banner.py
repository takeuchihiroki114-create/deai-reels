#!/usr/bin/env python3
"""YouTube チャンネルのバナー（2560x1440）を作る。文字は どの画面でも切れない中央 1546x423 に収める。

  python3 tools/banner.py images/ceiling_bulb.jpg output/_channel/banner.png
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import thumbnail2 as T
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

T.W, T.H = 2560, 1440
SAFE_Y0, SAFE_Y1 = (1440 - 423) // 2, (1440 + 423) // 2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("out")
    ap.add_argument("--name", default="真夜中の:w|朗読室:r")
    ap.add_argument("--sub", default="怪談朗読 ・ ヒトコワ ・ 土地の言い伝え")
    ap.add_argument("--size", type=int, default=205)
    ap.add_argument("--dark", type=float, default=0.55, help="写真の明るさ（1 でそのまま）")
    ap.add_argument("--font", default="ZenAntique-Regular.ttf")
    a = ap.parse_args()
    base = T.background(a.image)
    base = ImageEnhance.Brightness(base).enhance(a.dark).convert("RGBA")
    # 文字のうしろを少し暗く（横長の帯）
    band = Image.new("L", (T.W, T.H), 0)
    ImageDraw.Draw(band).rectangle((0, SAFE_Y0 - 40, T.W, SAFE_Y1 + 40), fill=150)
    band = band.filter(T.ImageFilter.GaussianBlur(90))
    shade = Image.new("RGBA", (T.W, T.H), (0, 0, 0, 255))
    shade.putalpha(band)
    base.alpha_composite(shade)
    y = SAFE_Y0 + 5
    T.draw_line(base, T.runs(a.name), T.ROOT / "fonts" / a.font, a.size, y, "center", "horror")
    if a.sub:
        f = ImageFont.truetype(str(T.ROOT / "fonts" / a.font), 56)
        d = ImageDraw.Draw(base)
        w = d.textlength(a.sub, font=f)
        d.text(((T.W - w) / 2, SAFE_Y1 - 84), a.sub, font=f, fill=(205, 200, 195, 255),
               stroke_width=4, stroke_fill=(0, 0, 0, 255))
    base.convert("RGB").save(a.out, quality=92)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
