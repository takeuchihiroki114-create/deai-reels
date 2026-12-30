"""本編のいちばん怖い場面を、YouTube ショート（縦 1080x1920・60秒まで）に切り出す。

- 上：大きな見出し（2行まで）
- 真ん中：本編の映像（焼き込み字幕のある下の帯は切り落とす）
- 下：大きな字幕（本編の subtitles.srt から、その区間だけ）
- 最後の2秒：「続きは本編で」
- 背景：同じ映像をぼかして暗くしたもの

使い方:
  python3 tools/short.py output/X/video.mp4 output/X/subtitles.srt 2:53.5 3:50.5 out.mp4 --title "数えては|いけない足音"
"""
import argparse
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONT_DIR = ROOT / "fonts"
TITLE_FONT = "Kaisei Tokumin ExtraBold"   # fonts/KaiseiTokumin-ExtraBold.ttf
SUB_FONT = "IPAGothic"


def sec(s):
    p = [float(x) for x in s.split(":")]
    return sum(v * 60 ** i for i, v in enumerate(reversed(p)))


def srt_items(path):
    t = Path(path).read_text()
    for blk in re.split(r"\n\s*\n", t.strip()):
        lines = blk.strip().splitlines()
        if len(lines) < 3:
            continue
        a, b = lines[1].split(" --> ")
        f = lambda x: sec(x.replace(",", "."))
        yield f(a), f(b), " ".join(lines[2:])


def ass_time(t):
    h, r = divmod(max(t, 0), 3600)
    m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("srt")
    ap.add_argument("start")
    ap.add_argument("end")
    ap.add_argument("out")
    ap.add_argument("--title", required=True, help="見出し。| で改行。*で囲んだ部分を赤に")
    ap.add_argument("--cut-bottom", type=float, default=0.2, help="本編の下から切り落とす割合（焼き込み字幕）")
    a = ap.parse_args()
    s, e = sec(a.start), sec(a.end)
    dur = e - s
    assert dur <= 60, f"{dur:.1f}秒。ショートは60秒まで"
    work = Path(a.out).with_suffix(".ass")

    def title_text(x):
        x = re.sub(r"\*(.+?)\*", r"{\\c&H1818D6&}\1{\\c&HF0F5F5&}", x)
        return x.replace("|", "\\N")

    ev = [f"Dialogue: 0,0:00:00.00,{ass_time(dur)},Title,,0,0,0,,{title_text(a.title)}"]
    for a0, b0, txt in srt_items(a.srt):
        if b0 <= s or a0 >= e:
            continue
        ev.append(f"Dialogue: 0,{ass_time(a0 - s)},{ass_time(min(b0, e) - s)},Sub,,0,0,0,,{txt}")
    ev.append(f"Dialogue: 0,{ass_time(dur - 2.2)},{ass_time(dur)},End,,0,0,0,,続きは本編で\\N{{\\fs52}}チャンネルの動画から")
    work.write_text(f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Title,{TITLE_FONT},118,&H00F0F5F5,&H00000000,&H000A0A0A,&H96000000,1,0,0,0,100,100,0,0,1,7,4,8,40,40,170,1
Style: Sub,{SUB_FONT},70,&H00FFFFFF,&H00000000,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,6,2,2,60,60,330,1
Style: End,{TITLE_FONT},80,&H00F0F5F5,&H00000000,&H000A0A0A,&HC8000000,1,0,0,0,100,100,0,0,3,24,0,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n")
    keep = 1 - a.cut_bottom
    fc = (
        f"[0:v]split[a][b];"
        f"[a]scale=-2:1920,crop=1080:1920,gblur=sigma=30,eq=brightness=-0.25[bg];"
        f"[b]crop=iw:ih*{keep}:0:0,scale=1080:-2[fg];"
        f"[bg][fg]overlay=0:(H-h)/2-40,"
        f"ass={work}:fontsdir={FONT_DIR},fade=t=in:st=0:d=0.4[v];"
        f"[0:a]afade=t=out:st={dur - 1.5}:d=1.5[aud]"
    )
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(s), "-t", str(dur), "-i", a.video,
                    "-filter_complex", fc, "-map", "[v]", "-map", "[aud]",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-r", "30", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", a.out], check=True)
    work.unlink()
    print("wrote", a.out, f"{dur:.1f}s")


if __name__ == "__main__":
    main()
