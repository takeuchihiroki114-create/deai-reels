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


# ---- 不気味なBGM（120秒・ループ用）：狂ったオルゴール＋不協和音のうねり＋低いうなり＋逆再生のスーッという音 ----
def conv_reverb(x, seconds=3.0, wet=0.45, seed=5):
    r = np.random.default_rng(seed)
    n = int(SR * seconds)
    ir = r.standard_normal(n) * np.exp(-np.arange(n) / SR * 6.9 / seconds)
    ir = lowpass(ir, 5000)
    L = len(x) + n
    y = np.fft.irfft(np.fft.rfft(x, L) * np.fft.rfft(ir, L), L)[: len(x)]
    y /= np.max(np.abs(y)) + 1e-9
    return (1 - wet) * x / (np.max(np.abs(x)) + 1e-9) + wet * y


r = np.random.default_rng(13)
LEN = 120
n = SR * LEN
t = np.arange(n) / SR

# 低いうなり（少しずらした音でゆっくり揺れる）
low = sum(a * np.sin(2 * np.pi * f * t + r.uniform(0, 6)) for f, a in [(41.2, 1.0), (41.6, 0.8), (61.7, 0.35), (87.3, 0.2)])
low *= 0.7 + 0.3 * np.sin(2 * np.pi * t / 13)

# 不協和音のうねり（短2度・増4度がぶつかる和音が、ゆっくり出入りする）
pad = np.zeros(n)
for f, period, phase in [(233.1, 23, 0.0), (246.9, 29, 1.7), (329.6, 31, 3.1), (466.2, 37, 4.4), (698.5, 41, 2.2)]:
    tone = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2.003 * t)
    swell = np.clip(np.sin(2 * np.pi * t / period + phase), 0, 1) ** 2
    pad += tone * swell * 0.18
pad = lowpass(pad, 1800)

# 音程の狂ったオルゴール（ぽつり、ぽつりと鳴る）
box = np.zeros(n)
notes = [440.0, 523.3, 622.3, 659.3, 740.0, 880.0, 1046.5, 1244.5]
pos = 3.0
while pos < LEN - 4:
    k = int(SR * 2.5)
    tt = np.arange(k) / SR
    f = r.choice(notes) * 2 ** (r.uniform(-0.45, 0.45) / 12)    # わずかに音を外す
    note = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * f * 3.98 * tt) * np.exp(-tt * 9)) * np.exp(-tt * 2.6)
    i = int(SR * pos)
    box[i:i + k] += note[: n - i] * r.uniform(0.5, 1.0)
    if r.random() < 0.35:                                     # ときどき2音続ける
        j = i + int(SR * r.uniform(0.25, 0.45))
        f2 = r.choice(notes) * 2 ** (r.uniform(-0.45, 0.45) / 12)
        box[j:j + k] += (np.sin(2 * np.pi * f2 * tt) * np.exp(-tt * 2.6))[: n - j] * 0.6
    pos += r.uniform(3.5, 8.5)

# 逆再生のような「スーッ」と、金属をこするような音（まれに）
fx = np.zeros(n)
for start in r.uniform(10, LEN - 10, 5):
    k = int(SR * 3.5)
    sw = lowpass(r.standard_normal(k), 2500, highpass=300) * np.linspace(0, 1, k) ** 3
    i = int(SR * start)
    fx[i:i + k] += sw * 0.5
for start in r.uniform(15, LEN - 10, 3):
    k = int(SR * 4)
    tt = np.arange(k) / SR
    f0 = r.uniform(900, 1400)
    scrape = np.sin(2 * np.pi * (f0 * tt + 40 * np.sin(2 * np.pi * 0.7 * tt))) * np.sin(np.pi * tt / 4) ** 2
    scrape += lowpass(r.standard_normal(k), 4000, highpass=1500) * 0.4 * np.sin(np.pi * tt / 4) ** 2
    i = int(SR * start)
    fx[i:i + k] += scrape * 0.12


def norm(x):
    return x / (np.max(np.abs(x)) + 1e-9)


mix = 0.55 * norm(low) + 0.45 * norm(pad) + 0.5 * norm(conv_reverb(box, 3.5, 0.55)) + 0.35 * norm(conv_reverb(fx, 2.5, 0.5, 9))
fade = int(SR * 3)
mix[:fade] *= np.linspace(0, 1, fade)
mix[-fade:] *= np.linspace(1, 0, fade)
save(bgm / "gen_eerie.wav", mix, peak=0.85)


# ---- 『夜更けの五話』用の効果音（ここから下は別の乱数で作るので、上の音は変わらない） ----
r2 = np.random.default_rng(23)

# 玄関の戸を、三回ゆっくり叩く音（木の戸）
def knock():
    n = int(SR * 0.35)
    t = np.arange(n) / SR
    body = sum(a * np.sin(2 * np.pi * f * t) for f, a in [(180, 1.0), (310, 0.5), (520, 0.25)]) * env(n, 0.001, 0.05)
    click = lowpass(r2.standard_normal(n), 3000, highpass=400) * env(n, 0.0005, 0.008)
    return body + 0.8 * click
k = [(0.15 + i * 0.85 + r2.uniform(-0.04, 0.04), knock(), 0.9) for i in range(3)]
save(se / "gen_knock.wav", reverb(place(2.8, k), fb=0.25), peak=0.8)

# センサーの明かりが点く「かちり」（廊下に響く）＋蛍光灯のかすかなうなり
n = int(SR * 1.8)
t = np.arange(n) / SR
c = lowpass(r2.standard_normal(n), 6000, highpass=1500) * env(n, 0.0003, 0.006)
c += 0.4 * np.sin(2 * np.pi * 2400 * t) * env(n, 0.0003, 0.01)
hum = (np.sin(2 * np.pi * 100 * t) + 0.3 * np.sin(2 * np.pi * 200 * t)) * np.clip((t - 0.05) / 0.3, 0, 1) * np.exp(-t * 1.2) * 0.04
save(se / "gen_light_click.wav", reverb(c + hum, delays=(0.043, 0.067, 0.101, 0.157), fb=0.4), peak=0.7)

# 黒電話のベル（一回分：ジリリリ…を約1.2秒）
n = int(SR * 2.0)
t = np.arange(n) / SR
bell = sum(a * np.sin(2 * np.pi * f * t) for f, a in [(1180, 1.0), (1530, 0.6), (2650, 0.3), (3900, 0.15)])
hammer = (np.sin(2 * np.pi * 20 * t) > 0).astype(float)       # 1秒に20回打つ
ring = bell * (0.55 + 0.45 * hammer) * np.clip(t / 0.01, 0, 1) * (t < 1.2) + bell * (t >= 1.2) * np.exp(-(t - 1.2) * 6)
save(se / "gen_phone_ring.wav", reverb(lowpass(ring, 5000), fb=0.25), peak=0.55)

# 振り子時計が打つ音（ボーン、を3回。九時の代わりに短く）
def gong(dur=3.0):
    k = int(SR * dur)
    tt = np.arange(k) / SR
    return sum(a * np.sin(2 * np.pi * f * tt) * np.exp(-tt * d) for f, a, d in
               [(392, 1.0, 1.2), (785, 0.45, 2.0), (1176, 0.25, 3.0), (1569, 0.12, 4.0), (196, 0.3, 0.9)]) * np.clip(tt / 0.003, 0, 1)
g = [(0.1 + i * 1.6, gong(), 0.8) for i in range(3)]
save(se / "gen_clock_chime.wav", conv_reverb(place(6.0, g), 2.0, 0.3, 17), peak=0.6)

# 時計の「こちこち」（少しずれた刻み）
def tick(f):
    k = int(SR * 0.08)
    tt = np.arange(k) / SR
    return np.sin(2 * np.pi * f * tt) * env(k, 0.0003, 0.006) + 0.5 * lowpass(r2.standard_normal(k), 5000, highpass=1500) * env(k, 0.0002, 0.003)
ticks = [(0.2 + i * 0.5 + (0.03 if i % 2 else 0), tick(2100 if i % 2 else 1700), 0.8) for i in range(9)]
save(se / "gen_clock_tick.wav", lowpass(place(4.8, ticks), 3500), peak=0.5)   # 受話器ごしなので高音を削る

# 水がしたたる音（ぽたっ、を不規則に）
def drop():
    k = int(SR * 0.25)
    tt = np.arange(k) / SR
    f = 900 + 1400 * np.exp(-tt * 40)                          # 音程が上がって消える「ぽちゃ」
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(k, 0.001, 0.04)
d = [(p, drop(), r2.uniform(0.5, 1.0)) for p in [0.2, 1.1, 1.75, 2.9, 3.4, 4.6]]
save(se / "gen_drip.wav", conv_reverb(place(5.5, d), 1.2, 0.35, 21), peak=0.5)

# すぐ耳もとでの、小さな息（ささやきの前触れ）
n = int(SR * 2.2)
t = np.arange(n) / SR
b = lowpass(r2.standard_normal(n), 2500, highpass=300)
b *= np.sin(np.pi * np.clip((t - 0.2) / 1.6, 0, 1)) ** 2
save(se / "gen_whisper_breath.wav", b, peak=0.35)
