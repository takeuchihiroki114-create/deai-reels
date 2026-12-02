"""E1-E4, E6, E7, E9, E10, E12: 論文どおりのパラメータで一度だけ検証（調整なし）
使い方: python3 calendar_edges.py [oanda|hist]"""
import sys, numpy as np, pandas as pd, holidays
from elib import Bars, perf, line, HIST

SRC = sys.argv[1] if len(sys.argv) > 1 else 'oanda'
START = '2005-01-01'
EQ = ['spx', 'nas', 'dow', 'rut', 'jp225', 'dax', 'ftse', 'stoxx', 'cac', 'asx', 'hsi']
if SRC == 'hist':
    EQ = [a for a in EQ if a in HIST]; START = '2011-01-01'
print(f'======== {SRC} ========  (年=年率リターン, α=バイ&ホールドで説明できない超過リターン)')

def load(a):
    try:
        return Bars(a, SRC)
    except FileNotFoundError:
        return None

def bh(b):
    c = b.daily_close(START); return c.pct_change().dropna(), c

# ---------- E1 夜間効果 ----------
print('\n[E1] 夜間(引け→翌寄り) と 日中(寄り→引け)。コスト込み')
pool_n, pool_i = [], []
for a in EQ:
    b = load(a)
    if b is None: continue
    d = b.days(START); O = pd.Series(b.at(b.local(d, b.open_t)), index=d); C = pd.Series(b.at(b.local(d, b.close_t)), index=d)
    ok = O.notna() & C.notna(); O, C = O[ok], C[ok]
    night = (O / C.shift(1) - 1 - 2 * b.cost / 1e4).dropna(); day = (C / O - 1 - 2 * b.cost / 1e4)
    r_bh = C.pct_change().dropna()
    print(line(f'{a} 夜間だけ保有', perf(night, bench=r_bh), True))
    print(line(f'{a} 日中だけ保有', perf(day, bench=r_bh), True))
    pool_n.append(night.rename(a)); pool_i.append(day.rename(a))
if pool_n:
    pn = pd.concat(pool_n, axis=1).mean(axis=1); pi = pd.concat(pool_i, axis=1).mean(axis=1)
    print(line('全指数平均 夜間', perf(pn))); print(line('全指数平均 日中', perf(pi)))

# ---------- E2 月替わり (T-1 〜 T+3) ----------
print('\n[E2] 月替わり: 月末前日の引けで買い → 翌月3営業日目の引けで売り')
for a in EQ:
    b = load(a)
    if b is None: continue
    r, c = bh(b); idx = c.index
    ym = idx.year * 12 + idx.month; pos = pd.Series(0.0, index=idx)
    # 各日の「月内の何営業日目か」(先頭=1) と「月末から何日目か」(最終日=0)
    first = pd.Series(ym).groupby(ym).cumcount().values + 1
    last = pd.Series(ym).groupby(ym).cumcount(ascending=False).values
    hold = (last == 0) | (first <= 3)           # その日のリターン(前日引け→当日引け)を取る日 = T, T+1..T+3
    pos[:] = hold.astype(float)
    sw = pos.diff().abs().fillna(pos)            # 入る/出る日
    pnl = (pos * r.reindex(idx).fillna(0) - sw * b.cost / 1e4).iloc[1:]
    print(line(f'{a} 月替わり', perf(pnl, bench=r), True))

# ---------- E3 FOMC 前ドリフト (前日14:00 → 当日14:00 ET) ----------
print('\n[E3] FOMC 声明前24時間だけ S&P500 を保有')
m = pd.read_parquet('/tmp/claude-0/-home-user-deai-reels/2327aba9-301f-5aee-b0fe-244b884d499f/scratchpad/fomc/meetings.parquet')
m = m[(m.meeting_type == 'scheduled') & m.has_statement]
ann = pd.DatetimeIndex(pd.to_datetime(m.meeting_end_date)); ann = ann[(ann >= START) & (ann < '2026-12-02')]
for a in ['spx', 'nas'] + (['dax'] if SRC == 'oanda' else []):
    b = load(a)
    if b is None: continue
    prev = ann - pd.offsets.BDay(1)
    e = b.at(b.local(prev, (14, 0)) if a != 'dax' else (pd.DatetimeIndex(prev) + pd.Timedelta(hours=14)).tz_localize('America/New_York').tz_convert('UTC'))
    x = b.at((pd.DatetimeIndex(ann) + pd.Timedelta(hours=14)).tz_localize('America/New_York').tz_convert('UTC'))
    rr = pd.Series(x / e - 1 - 2 * b.cost / 1e4, index=ann).dropna()
    for nm, s in [('IS', rr[rr.index < '2019']), ('OOS', rr[rr.index >= '2019'])]:
        print(f'  {a} {nm}: 回数{len(s):>3}  平均 {s.mean()*1e4:+6.1f}bp  t={s.mean()/s.std()*np.sqrt(len(s)):+.2f}  勝率{(s>0).mean()*100:4.0f}%', end='')
    # 比較: 普通の日の同じ24時間
    print()

# ---------- E4 押し目買い RSI(2) ----------
print('\n[E4] RSI(2)<10 かつ 200日線より上で買い、5日線を超えたら売り（引けで売買）')
def rsi2(c):
    d = c.diff(); up = d.clip(lower=0).ewm(alpha=1 / 2, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1 / 2, adjust=False).mean()
    return 100 - 100 / (1 + up / dn)
for a in EQ:
    b = load(a)
    if b is None: continue
    r, c = bh(b); R = rsi2(c); s200 = c.rolling(200).mean(); s5 = c.rolling(5).mean()
    pos = np.zeros(len(c)); h = 0
    for i in range(len(c)):
        if h == 0 and R.iloc[i] < 10 and c.iloc[i] > s200.iloc[i]: h = 1
        elif h == 1 and c.iloc[i] > s5.iloc[i]: h = 0
        pos[i] = h
    pos = pd.Series(pos, index=c.index).shift(1).fillna(0)          # 当日引けで決めて翌日のリターンを取る
    pnl = (pos * r.reindex(c.index).fillna(0) - pos.diff().abs().fillna(0) * b.cost / 1e4).iloc[1:]
    print(line(f'{a} RSI2押し目買い (保有{pos.mean()*100:.0f}%の日)', perf(pnl, bench=r), True))

# ---------- E6 200日線 / E7 ボラ管理 / E9 ハロウィン ----------
print('\n[E6] 200日線より上なら保有 / [E7] 前月のボラに反比例して建玉 / [E9] 11〜4月だけ保有')
for a in EQ:
    b = load(a)
    if b is None: continue
    r, c = bh(b); r = r.reindex(c.index).fillna(0)
    pos = (c > c.rolling(200).mean()).astype(float).shift(1).fillna(0)
    pnl = (pos * r - pos.diff().abs().fillna(0) * b.cost / 1e4).iloc[200:]
    print(line(f'{a} 200日線', perf(pnl, bench=r), True))
    mon = r.groupby([r.index.year, r.index.month]).transform('std')         # 当月の日次ボラ
    rv_prev = r.groupby([r.index.year, r.index.month]).std().shift(1)       # 前月の日次ボラ
    key = list(zip(r.index.year, r.index.month))
    rvp = pd.Series([rv_prev.get(k, np.nan) for k in key], index=r.index)
    target = r.expanding(250).std().shift(1)                                # 過去の平均的なボラ（先読みなし）
    w = (target / rvp).clip(upper=2.0).fillna(0)
    pnl = (w * r - w.diff().abs().fillna(0) * b.cost / 1e4).iloc[260:]
    print(line(f'{a} ボラ管理(最大2倍)', perf(pnl, bench=r), True))
    hal = pd.Series(np.isin(r.index.month, [11, 12, 1, 2, 3, 4]).astype(float), index=r.index)
    pnl = (hal * r - hal.diff().abs().fillna(0) * b.cost / 1e4)
    print(line(f'{a} ハロウィン(11-4月)', perf(pnl, bench=r), True))

# ---------- E10 米国の祝日前日 ----------
print('\n[E10] 米国市場の祝日の前営業日だけ保有')
nyse = holidays.financial_holidays('NYSE', years=range(2003, 2027))
for a in ['spx', 'nas', 'dow', 'rut']:
    b = load(a)
    if b is None: continue
    r, c = bh(b); idx = c.index
    pre = pd.Series([(d + pd.offsets.BDay(1)).date() in nyse for d in idx], index=idx).astype(float)
    pnl = pre * r.reindex(idx).fillna(0) - pre * 2 * b.cost / 1e4
    s = pnl[pre > 0]
    for nm, x in [('IS', s[s.index < '2019']), ('OOS', s[s.index >= '2019'])]:
        print(f'  {a} {nm}: 回数{len(x):>3} 平均{x.mean()*1e4:+6.1f}bp t={x.mean()/x.std()*np.sqrt(len(x)):+.2f}', end='')
    print(f'   (普通の日の平均 {r.mean()*1e4:+.1f}bp)')

# ---------- E12 金のセッション別 ----------
print('\n[E12] 金: UTC の時間帯ごとの平均リターン（コスト前, bp/日）')
b = load('gold')
if b is not None:
    d = b.days(START)
    sess = {'アジア 22-07UTC': (-2, 7), 'ロンドン 07-13UTC': (7, 13), 'NY 13-21UTC': (13, 21)}
    for nm, (h0, h1) in sess.items():
        t0 = (pd.DatetimeIndex(d) + pd.Timedelta(hours=h0)).tz_localize('UTC'); t1 = (pd.DatetimeIndex(d) + pd.Timedelta(hours=h1)).tz_localize('UTC')
        rr = pd.Series(b.at(t1) / b.at(t0) - 1, index=d).dropna()
        o = ''
        for ph, x in [('IS', rr[rr.index < '2019']), ('OOS', rr[rr.index >= '2019'])]:
            o += f' | {ph} {x.mean()*1e4:+5.2f}bp t={x.mean()/x.std()*np.sqrt(len(x)):+5.2f}'
        print(f'  {nm:<18}{o}')
