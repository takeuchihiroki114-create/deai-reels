"""チャンネル共通のオープニング（約5秒）を作る。全部の動画の冒頭に同じものを付ける。

流れ：真っ暗 →「かちり」と裸電球がまたたいて点く → 語り「今夜も、少しだけ、怖い話を。」
      → 狂ったオルゴール3音（チャンネルの音の目印）とともにチャンネル名 → 電球が消えて暗転

使い方: python3 tools/opening.py --name "夜更け怪談" [--line "今夜も、少しだけ、怖い話を。"] [--out output/_opening/opening.mp4]
AivisSpeech エンジンが必要（語りの声は本編と同じ 阿井田 茂 Heavy）。
"""
import argparse
import json
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build  # noqa: E402  本編と同じ声・音作りを使う
from build import FPS, H, ROOT, SR, W, run  # noqa: E402

DUR = 5.0          # 声の長さに合わせて main() で決め直す
CLICK_ON, VOICE_AT, NAME_AT, CLICK_OFF = 0.35, 0.6, 2.55, 4.45
# 怪談番組のナレーター風：一文を通して読ませ（区切って読ませると次の言葉が食い気味になる）、
# 読点の切れ目にあとから無音を足して間を作る。ゆっくり・抑揚ひかえめ・声を下げ、近くで話すような低音。
# 響き（エコー）は付けない（オーナー指示）
VOICE_STYLE = 118          # VOICEVOX 夜語トバリ（オーナー決定で本編の語りとそろえた。前は AivisSpeech 阿井田 茂 Heavy 1310138979）
VOICE_ENGINE = "voicevox"  # voicevox / aivis（--engine で変えられる）
VOICE_SPEED = 0.8
VOICE_INTON = 1.0
VOICE_PITCH_SCALE = -0.03  # エンジン側で少しだけ低く（本編の語りと同じ）
PAUSES = [0.7, 0.7]        # 読点で足す間（秒）
VOICE_PITCH = 1.0          # 声の高さ（1.0=そのまま＝オーナー決定。下げると響いて聞こえる）
NARRATOR_CHAIN = ("highpass=f=60,equalizer=f=120:t=q:w=1:g=4,equalizer=f=3000:t=q:w=1.2:g=-3,deesser=i=0.4,"
                  "acompressor=threshold=-24dB:ratio=3:attack=10:release=200:makeup=3")
NAME_FONT = ROOT / "fonts/ShipporiMinchoB1-ExtraBold.ttf"
BG = ROOT / "images/ceiling_bulb.jpg"


def motif():
    """音の目印：わずかに音程の外れたオルゴール3音＋低いうなり（自作・クレジット不要）"""
    n = int(SR * 2.6)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for start, f in [(0.0, 659.3 * 2 ** (-0.3 / 12)), (0.32, 622.3 * 2 ** (0.25 / 12)), (0.64, 440.0 * 2 ** (-0.35 / 12))]:
        i = int(SR * start)
        tt = t[: n - i]
        note = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * f * 3.98 * tt) * np.exp(-tt * 9)) * np.exp(-tt * 2.2)
        out[i:] += note * np.clip(tt / 0.002, 0, 1)
    drone = sum(a * np.sin(2 * np.pi * f * t) for f, a in [(55, 1.0), (55.4, 0.8), (82.4, 0.3)])
    drone *= np.sin(np.pi * np.clip(t / 2.6, 0, 1)) ** 2 * 0.25
    x = out
    # 響き
    r = np.random.default_rng(5)
    ir = r.standard_normal(int(SR * 2.5)) * np.exp(-np.arange(int(SR * 2.5)) / SR * 2.8)
    L = n + len(ir)
    wet = np.fft.irfft(np.fft.rfft(x, L) * np.fft.rfft(ir, L), L)[:n]
    y = 0.6 * x / np.max(np.abs(x)) + 0.4 * wet / np.max(np.abs(wet)) + drone
    return (y / np.max(np.abs(y))).astype(np.float32)


def narrate(line, style, pitch, work, engine=VOICE_ENGINE):
    """一文を通して合成 → 読点の切れ目（音の小さいところ）に無音を足す → 声の高さを下げる"""
    url = build.AIVIS if engine == "aivis" else build.ENGINE
    q = json.load(urllib.request.urlopen(urllib.request.Request(
        f"{url}/audio_query?" + urllib.parse.urlencode({"text": build.spoken(line), "speaker": style}), method="POST")))
    q.update(speedScale=VOICE_SPEED, intonationScale=VOICE_INTON,
             prePhonemeLength=0.15, postPhonemeLength=0.6, outputSamplingRate=SR)
    if engine == "aivis":
        q.update(tempoDynamicsScale=1.0)
    else:
        q.update(pitchScale=VOICE_PITCH_SCALE)
    raw = work / "line_raw.wav"
    raw.write_bytes(urllib.request.urlopen(urllib.request.Request(
        f"{url}/synthesis?speaker={style}", data=json.dumps(q).encode(),
        headers={"Content-Type": "application/json"})).read())
    x = build.load_audio(raw)
    # 10ms ごとの音量。話している範囲の内側で、音が小さい区間を探す
    hop = SR // 100
    rms = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, len(x) - hop, hop)])
    db = 20 * np.log10(rms + 1e-9)
    loud = np.where(db > db.max() - 30)[0]
    first, last = loud[0] + 15, loud[-1] - 15
    quiet = db < db.max() - 30
    runs, k = [], first
    while k < last:
        if quiet[k]:
            j = k
            while j < last and quiet[j]:
                j += 1
            runs.append((k, j))
            k = j
        k += 1
    n_pause = line.count("、")
    # 読点の数だけ、長い順に切れ目を選び、時間順に並べる。足りなければ一番音の小さい点を使う
    runs = sorted(sorted(runs, key=lambda r: r[1] - r[0], reverse=True)[:n_pause])
    if len(runs) < n_pause:
        print(f"注意：読点 {n_pause} か所のうち {len(runs)} か所しか切れ目が見つかりませんでした")
    out, prev = [], 0
    fade = int(0.015 * SR)
    for idx, (a_, b_) in enumerate(runs):
        cut = (a_ + b_) // 2 * hop
        seg = x[prev:cut].copy()
        seg[-fade:] *= np.linspace(1, 0, fade)
        out += [seg, np.zeros(int(PAUSES[min(idx, len(PAUSES) - 1)] * SR), np.float32)]
        prev = cut
    seg = x[prev:].copy()
    seg[:fade] *= np.linspace(0, 1, fade)
    out.append(seg)
    pre = work / "line_pre.wav"
    build.write_wav(pre, np.concatenate(out) * 0.9 / (np.max(np.abs(x)) + 1e-9))
    low = work / "line_low.wav"
    if pitch == 1.0:          # 元の声のまま（加工しない）
        return build.read_wav(pre)
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(pre), "-af",
         f"rubberband=pitch={pitch}:formant=preserved:transients=crisp:window=short:pitchq=quality", "-ar", str(SR), "-ac", "1", str(low)])
    return build.read_wav(low)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True, help="チャンネル名")
    ap.add_argument("--line", default="今夜も、少しだけ怖い話を。")
    ap.add_argument("--out", default="output/_opening/opening.mp4")
    ap.add_argument("--style", type=int, default=VOICE_STYLE, help="声のスタイルID")
    ap.add_argument("--engine", choices=["voicevox", "aivis"], default=VOICE_ENGINE)
    ap.add_argument("--pitch", type=float, default=VOICE_PITCH, help="声の高さ（1.0=そのまま）")
    a = ap.parse_args()

    out = ROOT / a.out
    work = ROOT / "build" / "_opening"
    cache = work / "tts"
    for d in (out.parent, work, cache):
        d.mkdir(parents=True, exist_ok=True)
    try:
        eng = build.AIVIS if a.engine == "aivis" else build.ENGINE
        urllib.request.urlopen(f"{eng}/version", timeout=3)
    except Exception:
        sys.exit(f"音声エンジン（{eng}）につながりません。音声は作らずに止めます。")

    # ---- 音 ----
    global DUR, NAME_AT, CLICK_OFF
    clip = narrate(a.line, a.style, a.pitch, work, a.engine)
    vlen = len(clip) / SR
    NAME_AT = VOICE_AT + max(vlen - 1.3, 1.2)   # 最後のひとことの途中で名前が出はじめる
    CLICK_OFF = VOICE_AT + vlen + 0.9
    DUR = CLICK_OFF + 0.5
    print(f"声 {vlen:.1f} 秒 / 全体 {DUR:.1f} 秒")
    n = int(SR * DUR)
    voice = np.zeros(n, np.float32)
    i = int(VOICE_AT * SR)
    voice[i:i + len(clip)] += clip[: n - i]
    raw, fx = work / "voice_raw.wav", work / "voice_fx.wav"
    build.write_wav(raw, voice / (np.max(np.abs(voice)) + 1e-9) * 0.7)
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-af", NARRATOR_CHAIN,
         "-ar", str(SR), "-ac", "1", str(fx)])
    voice = build.read_wav(fx)[:n]
    voice = np.pad(voice, (0, n - len(voice)))
    v_rms = np.sqrt(np.mean(voice[np.abs(voice) > 0.01] ** 2))

    click = build.load_audio(ROOT / "se/gen_light_click.wav")
    sfx = np.zeros(n, np.float32)
    for at, g in [(CLICK_ON, 0.9), (CLICK_OFF, 0.7)]:
        j = int(at * SR)
        c = click[: n - j]
        sfx[j:j + len(c)] += c * g
    m = motif()
    j = int((NAME_AT - 0.1) * SR)
    mm = m[: n - j]
    sfx[j:j + len(mm)] += mm * 0.55
    room = np.random.default_rng(7).standard_normal(n).astype(np.float32)
    room = np.cumsum(room) * 0.02
    room -= np.convolve(room, np.ones(4801) / 4801, "same")
    room = room / (np.sqrt(np.mean(room ** 2)) + 1e-9) * 10 ** (build.ROOM_TONE_DB / 20)
    mix = voice + sfx * v_rms / (np.sqrt(np.mean(sfx[np.abs(sfx) > 0.01] ** 2)) + 1e-9) * 0.5 + room
    fade = int(0.25 * SR)
    mix[-fade:] *= np.linspace(1, 0, fade)
    mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.89
    mix_raw, mix_wav = work / "mix_raw.wav", work / "mix.wav"
    build.write_wav(mix_raw, mix)
    meas = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(mix_raw), "-af",
                           f"loudnorm=I={build.LOUDNESS}:TP=-1.5:LRA=20:print_format=json", "-f", "null", "-"],
                          capture_output=True, text=True).stderr
    j = json.loads(meas[meas.rindex("{"):meas.rindex("}") + 1])
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mix_raw), "-af",
         f"loudnorm=I={build.LOUDNESS}:TP=-1.5:LRA=20:linear=true:measured_I={j['input_i']}:measured_TP={j['input_tp']}"
         f":measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}",
         "-ar", str(SR), "-ac", "1", str(mix_wav)])

    # ---- 映像：電球がまたたいて点き、最後に消える。名前は中央にゆっくり出て、少しだけ揺らぐ ----
    on = CLICK_ON
    # geq の中では時刻は T
    light = (f"if(lt(T,{on}),0,if(lt(T,{on}+0.08),0.7,if(lt(T,{on}+0.2),0.1,if(lt(T,{on}+0.3),1,"
             f"if(lt(T,{NAME_AT}+0.35),1,if(lt(T,{NAME_AT}+0.4),0.55,if(lt(T,{CLICK_OFF}),1,0)))))))")
    name_alpha = (f"if(lt(t,{NAME_AT}),0,if(lt(t,{NAME_AT}+0.8),(t-{NAME_AT})/0.8,"
                  f"if(lt(t,{CLICK_OFF}),1-0.25*lt(mod(t*7,1),0.12),0)))")
    name = a.name.replace("'", "")
    # 写真の左にある電球のまわりを切り出して、電球を左に、名前を右に置く
    vf = (f"crop=720:405:0:110,scale={W * 2}:{H * 2},"
          f"zoompan=z='1+0.04*on/{int(DUR * FPS)}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},"
          "eq=brightness=-0.03:saturation=0.35:contrast=1.1,"
          f"geq=lum='lum(X,Y)*({light})':cb='128+(cb(X,Y)-128)*({light})':cr='128+(cr(X,Y)-128)*({light})',"
          "noise=alls=14:allf=t,vignette=PI/3.6,"
          f"drawtext=fontfile={NAME_FONT}:text='{name}':fontsize=104:fontcolor=0xE4E4E4:borderw=2:bordercolor=0x000000"
          f":x=w*0.64-text_w/2:y=h*0.52-text_h/2:alpha='{name_alpha}'")
    run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", str(FPS), "-i", str(BG), "-i", str(mix_wav),
         "-vf", vf, "-t", str(DUR), "-map", "0:v", "-map", "1:a",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-maxrate", "12M", "-bufsize", "24M", "-pix_fmt", "yuv420p", "-r", str(FPS),
         "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-ac", "1", "-movflags", "+faststart", str(out)])
    print("完成:", out.relative_to(ROOT))


if __name__ == "__main__":
    main()
