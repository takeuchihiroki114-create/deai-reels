"""台本（scripts/<作品名>.md）から動画を組み立てる。

使い方: python3 tools/build.py scripts/真上の部屋.md [--bgm bgm/xxx.wav]
出力:   output/<作品名>/video.mp4 （作業ファイルは build/<作品名>/）
VOICEVOX エンジン（既定 http://127.0.0.1:50021）が必要。つながらなければ止まる。
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.parse
import urllib.request
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SR = 48000
FPS = 30
W, H = 1920, 1080
ENGINE = os.environ.get("VOICEVOX_URL", "http://127.0.0.1:50021")
FONT = "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf"

# 話者（名前 → VOICEVOX のスタイルID、クレジット名）
SPEAKERS = {
    "剣崎": (21, "剣崎雌雄"),
    "青山": (84, "青山龍星"),
}
VOICE = dict(speedScale=0.88, intonationScale=0.9, pitchScale=0.0,
             prePhonemeLength=0.15, postPhonemeLength=0.45, outputSamplingRate=SR)
BGM_GAIN = 0.10      # 約 -20dB（ナレーションより十分小さく）
SE_GAIN = 0.8
FADE_IN, FADE_OUT = 2.0, 1.0


def run(cmd):
    subprocess.run(cmd, check=True)


def read_wav(path):
    with wave.open(str(path)) as w:
        assert w.getframerate() == SR, f"{path}: {w.getframerate()}Hz（{SR}Hz が必要）"
        x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float32) / 32768
        if w.getnchannels() == 2:
            x = x.reshape(-1, 2).mean(axis=1)
    return x


def write_wav(path, x):
    x = np.clip(x, -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype("<i2").tobytes())


def load_audio(path):
    """wav 以外（mp3 など）も 48kHz mono に変換して読む"""
    path = Path(path)
    if path.suffix.lower() == ".wav":
        try:
            return read_wav(path)
        except AssertionError:
            pass
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-f", "s16le",
                          "-ac", "1", "-ar", str(SR), "-"], check=True, capture_output=True).stdout
    return np.frombuffer(raw, "<i2").astype(np.float32) / 32768


def tts(text, speaker_id, cache):
    key = hashlib.sha1(json.dumps([text, speaker_id, VOICE], ensure_ascii=False).encode()).hexdigest()[:16]
    path = cache / f"{key}.wav"
    if not path.exists():
        q = urllib.request.Request(f"{ENGINE}/audio_query?" + urllib.parse.urlencode(
            {"text": text, "speaker": speaker_id}), method="POST")
        query = json.load(urllib.request.urlopen(q))
        query.update(VOICE)
        s = urllib.request.Request(f"{ENGINE}/synthesis?speaker={speaker_id}", data=json.dumps(query).encode(),
                                   headers={"Content-Type": "application/json"})
        path.write_bytes(urllib.request.urlopen(s).read())
    return read_wav(path)


def parse(script):
    events = []
    for line in script.read_text().splitlines():
        line = line.strip()
        if m := re.match(r"^(\S+?)>\s*(.+)$", line):
            events.append(("say", m[1], m[2]))
        elif m := re.match(r"^\[間\s*([\d.]+)秒?\]$", line):
            events.append(("pause", float(m[1])))
        elif m := re.match(r"^\[暗転\s*([\d.]+)秒?\]$", line):
            events.append(("black", float(m[1])))
        elif m := re.match(r"^\[SE:\s*(.+?)\]$", line):
            events.append(("se", m[1]))
        elif m := re.match(r"^\[画像:\s*(.+?)\]$", line):
            events.append(("image", m[1]))
        elif m := re.match(r"^\[BGM:\s*(on|off)\]$", line):
            events.append(("bgm", m[1]))
        elif m := re.match(r"^\[タイトル:\s*(.+?)\]$", line):
            events.append(("title", m[1]))
    return events


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("--bgm", default="bgm/gen_drone.wav")
    args = ap.parse_args()

    script = (ROOT / args.script).resolve() if not Path(args.script).is_absolute() else Path(args.script)
    name = script.stem
    work = ROOT / "build" / name
    out = ROOT / "output" / name
    cache = work / "tts"
    for d in (work, out, cache):
        d.mkdir(parents=True, exist_ok=True)

    try:
        urllib.request.urlopen(f"{ENGINE}/version", timeout=3)
    except Exception:
        sys.exit(f"VOICEVOX エンジン（{ENGINE}）につながりません。音声は作らずに止めます。")

    # ---- タイムラインを組む ----
    t = 0.0
    voice_clips, se_clips, bgm_marks, segments, titles = [], [], [], [], []
    used_speakers = set()
    for ev in parse(script):
        kind = ev[0]
        if kind == "say":
            sid, credit = SPEAKERS[ev[1]]
            used_speakers.add(credit)
            clip = tts(ev[2], sid, cache)
            voice_clips.append((t, clip))
            t += len(clip) / SR
        elif kind == "pause":
            t += ev[1]
        elif kind == "black":
            segments.append((t, None))
            bgm_marks.append((t, "off"))
            t += ev[1]
        elif kind == "se":
            se_clips.append((t, load_audio(ROOT / ev[1])))
        elif kind == "image":
            segments.append((t, ROOT / ev[1]))
        elif kind == "bgm":
            bgm_marks.append((t, ev[1]))
        elif kind == "title":
            titles.append((t, ev[1]))
    total = t + 0.5
    print(f"長さ {total:.1f} 秒 / 台詞 {len(voice_clips)} / SE {len(se_clips)} / 画像 {len(segments)}")

    # ---- 音声 ----
    n = int(SR * total) + SR
    voice = np.zeros(n, np.float32)
    for st, c in voice_clips:
        i = int(st * SR)
        voice[i:i + len(c)] += c
    voice_raw = work / "voice_raw.wav"
    voice_fx = work / "voice_fx.wav"
    write_wav(voice_raw, voice / (np.max(np.abs(voice)) + 1e-9) * 0.7)
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(voice_raw), "-af", "aecho=0.8:0.5:60:0.25",
         "-ar", str(SR), "-ac", "1", str(voice_fx)])
    voice = read_wav(voice_fx)[:n]
    voice = np.pad(voice, (0, n - len(voice)))

    se = np.zeros(n, np.float32)
    for st, c in se_clips:
        i = int(st * SR)
        c = c[: n - i]
        se[i:i + len(c)] += c * SE_GAIN

    bgm_src = load_audio(ROOT / args.bgm)
    reps = int(np.ceil(n / len(bgm_src)))
    bgm = np.tile(bgm_src, reps)[:n]
    gain = np.zeros(n, np.float32)
    level, last = 0.0, 0
    for st, state in sorted(bgm_marks) + [(total + 1, "end")]:
        i = min(int(st * SR), n)
        gain[last:i] = level if not isinstance(level, tuple) else 0
        if state == "end":
            break
        target = 1.0 if state == "on" else 0.0
        if target != level:
            f = int((FADE_IN if target else FADE_OUT) * SR)
            j = min(i + f, n)
            gain[i:j] = np.linspace(level, target, j - i)
            last = j
        else:
            last = i
        level = target
    mix = voice + se + bgm * gain * BGM_GAIN
    mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.89
    mix_wav = work / "mix.wav"
    write_wav(mix_wav, mix[: int(SR * total)])

    # ---- 映像（画像ごとにゆっくりズーム → まとめて色・ざらつき・四すみ） ----
    seg_files = []
    bounds = segments + [(total, "end")]
    for k, ((st, img), (en, _)) in enumerate(zip(bounds, bounds[1:])):
        dur = en - st
        frames = max(1, round(dur * FPS))
        f = work / f"seg{k:02d}.mp4"
        if img is None:
            run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
                 f"color=black:s={W}x{H}:r={FPS}", "-frames:v", str(frames),
                 "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", str(f)])
        else:
            fade = min(0.8, dur / 4)
            vf = (f"scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2},"
                  f"zoompan=z='1+0.06*on/{frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
                  f":d=1:s={W}x{H}:fps={FPS},"
                  f"fade=t=in:st=0:d={fade:.2f},fade=t=out:st={dur - fade:.2f}:d={fade:.2f}")
            run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", str(FPS), "-i", str(img),
                 "-vf", vf, "-frames:v", str(frames),
                 "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", str(f)])
        seg_files.append(f)
    lst = work / "segments.txt"
    lst.write_text("".join(f"file '{p.name}'\n" for p in seg_files))

    look = "eq=brightness=-0.08:saturation=0.4:contrast=1.05,noise=alls=12:allf=t,vignette=PI/4"
    for st, text in titles:
        a = f"if(lt(t,{st}+1),(t-{st}),if(lt(t,{st}+4),1,({st}+5-t)))"
        look += (f",drawtext=fontfile={FONT}:text='{text}':fontsize=46:fontcolor=0xDDDDDD"
                 f":x=(w-text_w)/2:y=h-150:enable='between(t,{st},{st}+5)':alpha='{a}'")
    video = out / "video.mp4"
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
         "-i", str(mix_wav), "-vf", look, "-map", "0:v", "-map", "1:a",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-maxrate", "12M", "-bufsize", "24M", "-pix_fmt", "yuv420p", "-r", str(FPS),
         "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(video)])

    (work / "speakers.json").write_text(json.dumps(sorted(used_speakers), ensure_ascii=False))
    print("完成:", video.relative_to(ROOT))
    print("使った話者:", ", ".join(f"VOICEVOX:{s}" for s in sorted(used_speakers)))


if __name__ == "__main__":
    main()
