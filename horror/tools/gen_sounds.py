"""仮の効果音・BGMを数式で作る（自作なのでクレジット不要）。
本番ではユーザーが用意した se/・bgm/ の素材に差し替える。
出力: se/gen_*.wav, bgm/gen_drone.wav（48kHz mono 16bit）
"""
import wave
from pathlib import Path

import numpy as np

SR = 48000
ROOT = Path(__file__).resolve().parent.parent
rng = np.random.default_rng(7)


def save(path, x, peak=0.9):
    x = x / (np.max(np.abs(x)) + 1e-9) * peak
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype("<i2").tobytes())
    print("wrote", path.relative_to(ROOT))


def lowpass(x, cutoff, highpass=0.0):
    f = np.fft.rfft(x)
    freqs = np.fft.rfftfreq(len(x), 1 / SR)
    mask = 1 / (1 + (freqs / cutoff) ** 4)
    if highpass:
        mask *= 1 - 1 / (1 + (freqs / highpass) ** 4)
    return np.fft.irfft(f * mask, len(x))


def env(n, attack, decay):
    t = np.arange(n) / SR
    return np.minimum(t / attack, 1.0) * np.exp(-t / decay)


def thud(dur=0.5):
    """天井越しのこもった足音"""
    n = int(SR * dur)
    t = np.arange(n) / SR
    body = np.sin(2 * np.pi * (75 - 25 * t) * t) * env(n, 0.004, 0.07)
    noise = lowpass(rng.standard_normal(n), 300) * env(n, 0.002, 0.03) * 3
    return body + noise


def clank(dur=0.6):
    """外の鉄階段を踏む音"""
    n = int(SR * dur)
    t = np.arange(n) / SR
    ring = sum(a * np.sin(2 * np.pi * f * t) for f, a in [(380, 1.0), (610, 0.6), (1130, 0.25)])
    ring *= env(n, 0.002, 0.12)
    click = lowpass(rng.standard_normal(n), 2500) * env(n, 0.001, 0.015)
    return 0.5 * ring + click


def place(total, sounds):
    out = np.zeros(int(SR * total))
    for start, s, gain in sounds:
        i = int(SR * start)
        out[i:i + len(s)] += gain * s[: len(out) - i]
    return out


def reverb(x, delays=(0.031, 0.047, 0.071, 0.113), fb=0.35):
    y = x.copy()
    for d in delays:
        k = int(SR * d)
        y[k:] += fb * x[:-k]
    return y


se = ROOT / "se"
bgm = ROOT / "bgm"
se.mkdir(exist_ok=True)
bgm.mkdir(exist_ok=True)

# 天井の足音：ゆっくり6歩、最後は止まる
steps = [(0.2 + i * 0.72 + rng.uniform(-0.03, 0.03), thud(), 0.8 + 0.1 * (i % 2)) for i in range(6)]
save(se / "gen_steps_ceiling.wav", lowpass(place(4.8, steps), 400), peak=0.8)

# 鉄階段を一段ずつ降りてくる音：だんだん近く（大きく）なる
steps = [(0.2 + i * 0.66 + rng.uniform(-0.02, 0.02), clank(), 0.35 + 0.09 * i) for i in range(7)]
save(se / "gen_steps_stairs.wav", reverb(place(5.2, steps)), peak=0.75)

# 低い衝撃音
n = int(SR * 3.0)
t = np.arange(n) / SR
hit = np.sin(2 * np.pi * (48 * np.exp(-t * 0.4)) * t) * env(n, 0.005, 0.9)
hit += lowpass(rng.standard_normal(n), 150) * env(n, 0.003, 0.4) * 2
save(se / "gen_low_hit.wav", hit, peak=0.95)

# BGM：低いうなりと風のようなノイズ（90秒・ループ用）
n = int(SR * 90)
t = np.arange(n) / SR
drone = sum(a * np.sin(2 * np.pi * f * t) for f, a in [(55, 1.0), (55.35, 0.8), (82.4, 0.5), (110.6, 0.25), (164.3, 0.12)])
drone *= 0.75 + 0.25 * np.sin(2 * np.pi * t / 11.0)
wind = lowpass(rng.standard_normal(n), 700, highpass=120)
wind *= 0.5 + 0.5 * np.sin(2 * np.pi * t / 17.0 + 1.3) ** 2
x = drone / 2 + wind * 0.6 / np.std(wind) * 0.15
fade = int(SR * 2)
x[:fade] *= np.linspace(0, 1, fade)
x[-fade:] *= np.linspace(1, 0, fade)
save(bgm / "gen_drone.wav", x, peak=0.8)
