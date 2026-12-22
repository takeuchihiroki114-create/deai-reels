"""怖さに合わせて重なっていく BGM（build.py から使う）。

台本の書き方：
  [怖さ: 0〜3]        BGM の重なり具合。BGM が on の間だけ鳴る（何も書かなければ 1）
      0 = 低いうなりだけ（ふつうの場面）
      1 = うなり＋狂ったオルゴール（少し不穏）
      2 = ＋不協和の弦（違和感がはっきりしてくる）
      3 = ＋心臓の音（いちばん怖いところ）
  [環境: se/fs/amb_river_night.flac]   その場所の環境音を薄く流し続ける（[環境: off] で止める）
  [BGM: off] の直前が怖さ2以上なら、6秒前から音がじわじわ大きくなって、off で急に切れる（ライザー → 無音）
音はすべて自作か freesound の CC0（se/fs/CREDITS.tsv）なので、クレジット不要。
"""
import numpy as np
from scipy.signal import lfilter

SR = 48000
SMOOTH = 3.0          # 怖さが変わるときに、何秒かけて音を入れ替えるか
RISER_SEC = 6.0
LOOP_SEC = 90.0
# 怖さごとの各層の大きさ（drone, eerie, strings, heart）
_W = {0: (0.9, 0.0, 0.0, 0.0),
      1: (0.8, 0.75, 0.0, 0.0),
      2: (0.8, 0.7, 0.75, 0.0),
      3: (0.9, 0.5, 0.9, 0.8)}
LEVEL_DB = {0: -3, 1: 0, 2: 3, 3: 5}    # 怖さが上がるほど、全体も少し大きくする（声の合間で気づくくらい）
WEIGHTS = {k: tuple(w * 10 ** (LEVEL_DB[k] / 20) for w in v) for k, v in _W.items()}


def ref_rms():
    """怖さ1のときの BGM の大きさ（層はどれも大きさ1にそろえてあり、互いに関係がないので2乗和の平方根）。"""
    return float(np.sqrt(sum(w ** 2 for w in WEIGHTS[1])))


def _norm(x):
    return (x / (np.sqrt(np.mean(x ** 2)) + 1e-9)).astype(np.float32)


def _lowpass(x, cutoff):
    a = np.exp(-2 * np.pi * cutoff / SR)
    return lfilter([1 - a], [1, -a], x).astype(np.float32)


def drone(n, rng):
    """耳ではほとんど聞こえない低いうなり（ゆっくりうねる）。"""
    t = np.arange(n) / SR
    x = (np.sin(2 * np.pi * 41.2 * t) + 0.8 * np.sin(2 * np.pi * 43.65 * t + 1.0)
         + 0.35 * np.sin(2 * np.pi * 61.7 * t + 2.0) + 0.2 * np.sin(2 * np.pi * 82.4 * t))
    x *= 0.75 + 0.25 * np.sin(2 * np.pi * t / 17.0)
    noise = _lowpass(rng.standard_normal(n).astype(np.float32), 120) * 3
    return _norm(x + noise)


def strings(n, rng):
    """半音ずつぶつかる弦の和音（にじんで、ゆっくり揺れる）。"""
    t = np.arange(n) / SR
    x = np.zeros(n, np.float32)
    for f in (196.0, 207.65, 293.66, 311.13, 415.3):
        for d in (-0.6, 0.0, 0.7):          # 少しずつずらして重ねる（合奏っぽく）
            ph = rng.uniform(0, 2 * np.pi)
            vib = 0.004 * np.sin(2 * np.pi * rng.uniform(4.5, 5.5) * t + ph)
            saw = 2 * ((((f + d) * t * (1 + vib)) + ph / 6.283) % 1.0) - 1
            x += saw.astype(np.float32)
    x = _lowpass(_lowpass(x, 900), 900)
    x *= (0.55 + 0.45 * np.sin(2 * np.pi * t / 9.0 - 1.5)) ** 2   # 大きくなったり小さくなったり
    return _norm(x)


def heartbeat(n, rng):
    """ドクン、ドクン（少しずつ速くなる）。"""
    x = np.zeros(n, np.float32)
    k = int(0.03 * SR); env = np.exp(-np.arange(k * 6) / k)
    tt = np.arange(len(env)) / SR
    thump = (np.sin(2 * np.pi * 52 * tt) * env).astype(np.float32)
    pos, bpm = 0.0, 58.0
    while True:
        for off, g in ((0.0, 1.0), (0.24, 0.6)):          # ドッ・クン
            i = int((pos + off) * SR)
            if i + len(thump) >= n:
                return _norm(_lowpass(x, 200))
            x[i:i + len(thump)] += thump * g
        pos += 60 / bpm
        bpm = min(bpm + 0.25, 78)


def riser(rng):
    """6秒かけて、こすれる音が高く・大きくなる。最後は急に切れる。"""
    m = int(RISER_SEC * SR)
    t = np.arange(m) / SR
    p = t / RISER_SEC
    noise = rng.standard_normal(m).astype(np.float32)
    lo = _lowpass(noise, 300)
    hi = _lowpass(noise, 2500)
    sweep = lo * (1 - p) + hi * p
    tone = np.sin(2 * np.pi * np.cumsum(70 + 160 * p ** 2) / SR)
    return _norm((sweep + 0.6 * tone) * p ** 2.2)


def loop(src, n):
    """環境音を、つなぎ目が目立たないように重ねながら繰り返す。"""
    if len(src) >= n:
        return src[:n]
    fade = min(int(2 * SR), len(src) // 4)
    step = len(src) - fade
    out = np.zeros(n + len(src), np.float32)
    w = np.ones(len(src), np.float32)
    w[:fade] = np.linspace(0, 1, fade); w[-fade:] = np.linspace(1, 0, fade)
    for i in range(0, n, step):
        out[i:i + len(src)] += src * w
    return out[:n]


def smooth_steps(points, n, default):
    """(秒, 値) の並びから、SMOOTH 秒かけて切り替わる曲線を作る。"""
    v = np.full(n, default, np.float32)
    for t, val in sorted(points):
        v[int(t * SR):] = val
    k = int(SMOOTH * SR)
    c = np.cumsum(np.concatenate([[0], v]))
    sm = np.empty_like(v)
    sm[k:] = (c[k + 1:] - c[1:-k]) / k
    sm[:k] = v[:k]
    return sm


def build_score(n, tension_marks, off_times, eerie_src, load_audio=None, seed=3):
    """BGM 本体（音量は声に合わせて build.py が決める）。"""
    rng = np.random.default_rng(seed)
    eerie = _norm(np.tile(eerie_src, int(np.ceil(n / len(eerie_src))))[:n])
    m = min(n, int(LOOP_SEC * SR))      # 層は 90 秒分だけ作って、つなぎ目をぼかして繰り返す（メモリ節約）
    layers = [eerie] + [loop(f(m, rng), n) for f in (drone, strings, heartbeat)]
    layers = [layers[1], layers[0], layers[2], layers[3]]
    out = np.zeros(n, np.float32)
    for li, layer in enumerate(layers):
        pts = [(t, WEIGHTS[int(v)][li]) for t, v in tension_marks]
        out += layer * smooth_steps(pts, n, WEIGHTS[1][li])
    # BGM が消える直前のライザー（怖さ2以上のときだけ）
    r = riser(rng)
    for t in off_times:
        level = max([v for tt, v in tension_marks if tt <= t] or [1])
        if level < 2:
            continue
        e = int(t * SR); s = max(0, e - len(r))
        out[s:e] += r[len(r) - (e - s):] * 1.3
    return out


def build_ambience(n, amb_marks, load_audio):
    """[環境: ...] の環境音（場面ごとに 3 秒で入れ替える）。"""
    out = np.zeros(n, np.float32)
    marks = sorted(amb_marks) + [(n / SR, None)]
    for (t, path), (t2, _) in zip(marks, marks[1:]):
        if path in (None, "off"):
            continue
        i, j = int(t * SR), min(int(t2 * SR), n)
        seg = loop(_norm(load_audio(path)), j - i)
        f = min(int(3 * SR), (j - i) // 2)
        seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
        out[i:j] += seg
    return out
