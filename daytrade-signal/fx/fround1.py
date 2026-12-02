"""FX ラウンド1: 仕組みに理由がある仮説 + 個人に人気の定番。IS (2010-2018) のみ表示。
使い方: python3 fround1.py <データフォルダ>  （<フォルダ>/<pair>.parquet）"""
import sys, os, numpy as np, pandas as pd, jpholiday
from fxlib import load, Px, trades, summarize, fmt, local_days, at_local, COST, SPLIT

D = sys.argv[1]; SRC = os.path.basename(D.rstrip('/'))
IS0 = '2010-01-01'
P = {}
def px(p):
    if p not in P:
        P[p] = Px(load(f'{D}/{p}.parquet'));
    return P[p]
def show(lbl, t):
    t = t[(t.date >= IS0) & (t.date < SPLIT)]
    print(f'{lbl:<44} {fmt(summarize(t), ("IS",))}')

USD_BASE = {'usdjpy': -1, 'usdcad': -1, 'usdchf': -1}   # USD が分子 → 「ドル売り」は -1
MAJ = ['eurusd', 'gbpusd', 'audusd', 'nzdusd', 'usdjpy', 'usdcad', 'usdchf']

# ---------- F1 五十日 (USDJPY, 東京時間) ----------
print(f'===== {SRC} =====')
x = px('usdjpy')
days = local_days(x, 'Asia/Tokyo', IS0, SPLIT)
days = days[[not jpholiday.is_holiday(d) for d in days]]
def is_gotobi(days):
    g = np.zeros(len(days), bool)
    for i, d in enumerate(days):
        nxt = days[i + 1] if i + 1 < len(days) else d + pd.Timedelta(days=1)
        for c in pd.date_range(d, nxt - pd.Timedelta(days=1)):
            if c.day in (5, 10, 15, 20, 25) or c.is_month_end: g[i] = True
    return g
g = is_gotobi(days)
for (h0, m0), (h1, m1), side, nm in [((8, 0), (9, 55), 1, '8:00買い→9:55'), ((9, 0), (9, 55), 1, '9:00買い→9:55'),
                                     ((9, 56), (11, 0), -1, '9:56売り→11:00')]:
    for mask, tag in [(g, '五十日'), (~g, '(対照)それ以外')]:
        dd = days[mask]
        t = trades(x, at_local(dd, (h0, m0), 'Asia/Tokyo'), at_local(dd, (h1, m1), 'Asia/Tokyo'), np.full(len(dd), side), COST['usdjpy'])
        show(f'F1 {tag} USDJPY {nm}', t)

# ---------- F2 時間帯スキャン (UTC の各1時間) ----------
print('\nF2 時間帯スキャン: IS で |t|>3 かつ コスト後プラスの時間帯')
f2 = []
for p in MAJ + ['eurjpy', 'gbpjpy', 'audjpy', 'eurgbp', 'xauusd']:
    x = px(p); days = local_days(x, 'UTC', IS0, SPLIT)
    for h in range(24):
        e = days + pd.Timedelta(hours=h); e = e.tz_localize('UTC'); xx = e + pd.Timedelta(hours=1)
        pe, pxx = x.at(e), x.at(xx); r = (pxx / pe - 1) * 1e4; r = r[np.isfinite(r)]
        if len(r) < 500: continue
        tt = r.mean() / r.std() * np.sqrt(len(r))
        if abs(tt) > 3 and abs(r.mean()) > 2 * COST[p]:
            f2.append((p, h, round(r.mean(), 2), round(tt, 2)))
for p, h, m, tt in f2:
    print(f'  {p} UTC{h:02d}-{h+1:02d}時  平均 {m:+.2f}bp  t={tt:+.2f}  → {"買い" if m > 0 else "売り"}')
pd.DataFrame(f2, columns=['pair', 'hour', 'mean_bp', 't']).to_csv(f'f2_{SRC}.csv', index=False)

# ---------- F3 ロンドン16時 Fix の反転 ----------
print()
for p in MAJ:
    x = px(p); days = local_days(x, 'Europe/London', IS0, SPLIT)
    pre = x.at(at_local(days, (16, 0), 'Europe/London')) / x.at(at_local(days, (15, 30), 'Europe/London')) - 1
    side = -np.sign(pre)
    t = trades(x, at_local(days, (16, 3), 'Europe/London'), at_local(days, (16, 30), 'Europe/London'), side, COST[p])
    show(f'F3 Fix前の動きに逆張り 16:03→16:30 {p}', t)
# 合算
tt = []
for p in MAJ:
    x = px(p); days = local_days(x, 'Europe/London', IS0, SPLIT)
    pre = x.at(at_local(days, (16, 0), 'Europe/London')) / x.at(at_local(days, (15, 30), 'Europe/London')) - 1
    tt.append(trades(x, at_local(days, (16, 3), 'Europe/London'), at_local(days, (16, 30), 'Europe/London'), -np.sign(pre), COST[p]))
show('F3 合算(7ペア)', pd.concat(tt))

# ---------- F4 月末リバランス (SPX の月初来騰落 → 月末 15:00→16:00 London でドル売買) ----------
spx = px('spxusd')
tt = []
for p in MAJ:
    x = px(p); days = local_days(x, 'Europe/London', IS0, SPLIT)
    s = pd.Series(days, index=days); me = s.groupby([days.year, days.month]).max().values   # 月の最終営業日
    me = pd.DatetimeIndex(me)
    prev_me = me[:-1]; me = me[1:]
    spx_mtd = spx.at(at_local(me, (14, 55), 'Europe/London')) / spx.at(at_local(prev_me, (16, 0), 'Europe/London')) - 1
    usd_side = np.where(spx_mtd > 0, -1, 1)           # 株高 → ドル売り
    # xxxUSD: ドル売り = xxx 買い (+1)。USDxxx: ドル売り = -1
    side = np.where(p in USD_BASE, usd_side, -usd_side)
    t = trades(x, at_local(me, (15, 0), 'Europe/London'), at_local(me, (16, 0), 'Europe/London'), side, COST[p])
    tt.append(t)
show('F4 月末 株高ならドル売り(15:00→16:00 London)', pd.concat(tt))

# ---------- F5 アジアレンジのロンドン・ブレイク ----------
for p in ['gbpusd', 'eurusd', 'usdjpy', 'gbpjpy']:
    x = px(p); days = local_days(x, 'Europe/London', IS0, SPLIT)
    rows_f, rows_r = [], []
    a0 = at_local(days, (0, 0), 'Europe/London'); a1 = at_local(days, (7, 0), 'Europe/London')
    b1 = at_local(days, (11, 0), 'Europe/London'); ex = at_local(days, (16, 0), 'Europe/London')
    for i, d in enumerate(days):
        if pd.isna(a0[i]) or pd.isna(ex[i]): continue
        i0, i1 = x.window(a0[i], a1[i]); j1, _ = x.window(b1[i], b1[i]); k1, _ = x.window(ex[i], ex[i])
        if i1 - i0 < 200 or k1 <= i1: continue
        hi, lo = x.h[i0:i1].max(), x.l[i0:i1].min()
        for j in range(i1, j1):
            if x.c[j] > hi or x.c[j] < lo:
                side = 1 if x.c[j] > hi else -1; ep = x.c[j]; stop = lo if side > 0 else hi; xp = x.c[k1 - 1]
                path = x.l[j + 1:k1] if side > 0 else x.h[j + 1:k1]
                hit = np.where(path <= stop)[0] if side > 0 else np.where(path >= stop)[0]
                if len(hit): xp = stop
                rows_f.append((d, side, side * (xp / ep - 1) * 1e4 - 2 * COST[p]))
                rows_r.append((d, -side, -side * (x.c[k1 - 1] / ep - 1) * 1e4 - 2 * COST[p]))
                break
    show(f'F5 アジアレンジ ブレイク順張り {p}', pd.DataFrame(rows_f, columns=['date', 'side', 'bp']))
    show(f'F5 アジアレンジ ブレイク逆張り(16時まで) {p}', pd.DataFrame(rows_r, columns=['date', 'side', 'bp']))

# ---------- F6 NY 8:30 発表直後の動きに順張り ----------
tt = {10: [], 12: []}
for p in MAJ:
    x = px(p); days = local_days(x, 'America/New_York', IS0, SPLIT)
    r = x.at(at_local(days, (8, 45), 'America/New_York')) / x.at(at_local(days, (8, 29), 'America/New_York')) - 1
    sd = pd.Series(r).shift(1).rolling(60, min_periods=30).std().values
    side = np.where(np.abs(r) > 1.5 * sd, np.sign(r), 0)
    for h in tt:
        tt[h].append(trades(x, at_local(days, (8, 46), 'America/New_York'), at_local(days, (h, 0), 'America/New_York'), side, COST[p]))
for h in tt: show(f'F6 8:30-8:45の急変に順張り →{h}:00 ET (7ペア)', pd.concat(tt[h]))

# ---------- F7 週明けの窓埋め ----------
tt = []
for p in MAJ + ['gbpjpy', 'audjpy']:
    x = px(p); days = local_days(x, 'America/New_York', IS0, SPLIT)
    fri = days[days.dayofweek == 4]; sun = fri + pd.Timedelta(days=2)
    pf = x.at(at_local(fri, (16, 55), 'America/New_York'))
    t_open = at_local(sun, (17, 30), 'America/New_York'); po = x.at(t_open)
    gap = po / pf - 1
    side = np.where(np.abs(gap) > 0.002, -np.sign(gap), 0)
    # 窓埋め(金曜終値)で利確、だめなら月曜 9:00 ET で決済。日曜早朝のスプレッド拡大を見込みコスト+1bp
    for i in np.where(side != 0)[0]:
        a, b = x.window(t_open[i], at_local(sun[i:i+1] + pd.Timedelta(days=1), (9, 0), 'America/New_York')[0])
        if b <= a: continue
        ep = po[i]; tgt = pf[i]
        path_hit = np.where((x.h[a:b] >= tgt) & (x.l[a:b] <= tgt))[0] if True else []
        hit = np.where((x.l[a:b] <= tgt) if side[i] > 0 else (x.h[a:b] >= tgt))[0]
        xp = tgt if len(hit) else x.c[b - 1]
        tt.append((sun[i], side[i], side[i] * (xp / ep - 1) * 1e4 - 2 * COST[p] - 2))
show('F7 週明け窓>0.2% 窓埋め狙い (9ペア)', pd.DataFrame(tt, columns=['date', 'side', 'bp']))
