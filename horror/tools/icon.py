#!/usr/bin/env python3
"""YouTube チャンネルのアイコン（800x800。丸く切り抜かれる）を作る。

  python3 tools/icon.py images/cedar_fog.jpg output/_channel/icon.png --char "夜:r"
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import thumbnail2 as T
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

T.W, T.H = 800, 800


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("out")
    ap.add_argument("--char", default="夜:r")
    ap.add_argument("--size", type=int, default=470)
    ap.add_argument("--dark", type=float, default=0.5)
    ap.add_argument("--font", default="ZenAntique-Regular.ttf")
    a = ap.parse_args()
    base = T.background(a.image)
    base = ImageEnhance.Brightness(base).enhance(a.dark).convert("RGBA")
    if a.char:
        T.draw_line(base, T.runs(a.char), T.ROOT / "fonts" / a.font, a.size, (T.H - a.size) / 2 - a.size * 0.12, "center", "horror")
    base.convert("RGB").save(a.out)
    # 丸く切ったときの見え方（確認用）
    m = Image.new("L", (T.W, T.H), 0)
    ImageDraw.Draw(m).ellipse((0, 0, T.W, T.H), fill=255)
    prev = Image.new("RGB", (T.W, T.H), (255, 255, 255))
    prev.paste(base.convert("RGB"), (0, 0), m)
    prev.save(str(Path(a.out).with_suffix("")) + "_丸.png")
    print("wrote", a.out)


if __name__ == "__main__":
    main()
