"""FX ラウンド2: ラウンド1の候補を詰める / 疑わしいものを潰す（IS のみ）"""
import sys, os, numpy as np, pandas as pd, jpholiday
from fxlib import load, Px, trades, summarize, fmt, local_days, at_local, COST, SPLIT

D = sys.argv[1]; SRC = os.path.basename(D.rstrip('/')); IS0 = '2010-01-01'
P = {}
def px(p, d=D):
    k = (d, p)
    if k not in P: P[k] = Px(load(f'{d}/{p}.parquet'))
    return P[k]
def show(lbl, t, keys=('IS',)):
    t = t[(t.date >= IS0)] if 'OOS' in keys else t[(t.date >= IS0) & (t.date < SPLIT)]
    print(f'{lbl:<50} {fmt(summarize(t), keys)}')
print(f'===== {SRC} =====')

# ---- F1 五十日: 入る時刻と出る時刻の頑健性 ----
x = px('usdjpy'); days = local_days(x, 'Asia/Tokyo', IS0, SPLIT); days = days[[not jpholiday.is_holiday(d) for d in days]]
from fround1_utils import is_gotobi
g = is_gotobi(days)
for h0 in [(6, 0), (7, 0), (8, 0), (8, 30)]:
    for h1 in [(9, 50), (9, 55)]:
        t = trades(x, at_local(days[g], h0, 'Asia/Tokyo'), at_local(days[g], h1, 'Asia/Tokyo'), np.ones(g.sum()), COST['usdjpy'])
        show(f'F1 五十日 {h0[0]}:{h0[1]:02d}買い→{h1[0]}:{h1[1]:02d}', t)
# 月末(五十日のうち月末だけ) / 5・10日 ...
dd = days[g]; me = np.array([any(c.is_month_end for c in pd.date_range(d, d + pd.Timedelta(days=3)) if c.month == d.month) for d in dd])
for mask, nm in [(me, '月末を含む'), (~me, '月末以外の五十日')]:
    t = trades(x, at_local(dd[mask], (7, 0), 'Asia/Tokyo'), at_local(dd[mask], (9, 55), 'Asia/Tokyo'), np.ones(mask.sum()), COST['usdjpy'])
    show(f'F1 {nm} 7:00→9:55', t)

# ---- F5 アジアレンジ・ブレイク: 円絡み全般で同じか / 決済時刻 ----
def asian_break(p, exit_hhmm=(16, 0), stop_on=True):
    x = px(p); days = local_days(x, 'Europe/London', IS0, SPLIT); rows = []
    a0 = at_local(days, (0, 0), 'Europe/London'); a1 = at_local(days, (7, 0), 'Europe/London')
    b1 = at_local(days, (11, 0), 'Europe/London'); ex = at_local(days, exit_hhmm, 'Europe/London')
    for i, d in enumerate(days):
        if pd.isna(a0[i]) or pd.isna(ex[i]) or pd.isna(b1[i]): continue
        i0, i1 = x.window(a0[i], a1[i]); j1, _ = x.window(b1[i], b1[i]); k1, _ = x.window(ex[i], ex[i])
        if i1 - i0 < 200 or k1 <= j1: continue
        hi, lo = x.h[i0:i1].max(), x.l[i0:i1].min()
        for j in range(i1, j1):
            if x.c[j] > hi or x.c[j] < lo:
                side = 1 if x.c[j] > hi else -1; ep = x.c[j]; stop = lo if side > 0 else hi; xp = x.c[k1 - 1]
                if stop_on:
                    path = x.l[j + 1:k1] if side > 0 else x.h[j + 1:k1]
                    if (path <= stop).any() if side > 0 else (path >= stop).any(): xp = stop
                rows.append((d, side, side * (xp / ep - 1) * 1e4 - 2 * COST[p]))
                break
    return pd.DataFrame(rows, columns=['date', 'side', 'bp'])
for p in ['usdjpy', 'eurjpy', 'gbpjpy', 'audjpy', 'eurusd', 'gbpusd', 'audusd', 'usdchf', 'usdcad']:
    show(f'F5 アジアレンジ順張り {p} →16:00', asian_break(p))
for ex in [(11, 0), (13, 0), (20, 0)]:
    show(f'F5 アジアレンジ順張り usdjpy →{ex[0]}:00', asian_break('usdjpy', ex))
show('F5 アジアレンジ順張り usdjpy 損切りなし', asian_break('usdjpy', stop_on=False))

# ---- F7 週明け窓: 開始直後を避ける ----
for ent in [(17, 30), (19, 0), (20, 0)]:
    tt = []
    for p in ['eurusd', 'gbpusd', 'audusd', 'nzdusd', 'usdjpy', 'usdcad', 'usdchf', 'gbpjpy', 'audjpy']:
        x = px(p); days = local_days(x, 'America/New_York', IS0, SPLIT)
        fri = days[days.dayofweek == 4]; sun = fri + pd.Timedelta(days=2)
        pf = x.at(at_local(fri, (16, 55), 'America/New_York'))
        te = at_local(sun, ent, 'America/New_York'); po = x.at(te)
        side = np.where(np.abs(po / pf - 1) > 0.002, -np.sign(po / pf - 1), 0)
        mon9 = at_local(sun + pd.Timedelta(days=1), (9, 0), 'America/New_York')
        for i in np.where(side != 0)[0]:
            if pd.isna(te[i]) or pd.isna(mon9[i]): continue
            a, b = x.window(te[i], mon9[i])
            if b <= a: continue
            hit = np.where((x.h[a:b] >= pf[i]) if side[i] > 0 else (x.l[a:b] <= pf[i]))[0]   # 買い=窓は上にある
            xp = pf[i] if len(hit) else x.c[b - 1]
            tt.append((sun[i], side[i], side[i] * (xp / po[i] - 1) * 1e4 - 2 * COST[p] - 2, len(hit) > 0))
    t = pd.DataFrame(tt, columns=['date', 'side', 'bp', 'filled'])
    t_ = t[(t.date >= IS0) & (t.date < SPLIT)]
    show(f'F7 窓埋め 日曜{ent[0]}:{ent[1]:02d}ET入り', t)
    print(f'      窓が埋まった割合 {t_.filled.mean()*100:.0f}% / 埋まらなかった時の平均 {t_[~t_.filled].bp.mean():+.1f}bp')

# ---- F4 月末: SPX をもう一方のソースに差し替えて食い違いの原因を探る ----
other = D.replace('/hist', '/oanda') if '/hist' in D else D.replace('/oanda', '/hist')
for spx_src, nm in [(D, '自ソースSPX'), (other, '他ソースSPX')]:
    spx = px('spxusd', spx_src); tt = []
    for p in ['eurusd', 'gbpusd', 'audusd', 'nzdusd', 'usdjpy', 'usdcad', 'usdchf']:
        x = px(p); days = local_days(x, 'Europe/London', IS0, SPLIT)
        s = pd.Series(days, index=days); me = pd.DatetimeIndex(s.groupby([days.year, days.month]).max().values)
        prev_me, me = me[:-1], me[1:]
        mtd = spx.at(at_local(me, (14, 55), 'Europe/London')) / spx.at(at_local(prev_me, (16, 0), 'Europe/London')) - 1
        usd_side = np.where(mtd > 0, -1, np.where(mtd < 0, 1, 0))
        side = usd_side if p in ('usdjpy', 'usdcad', 'usdchf') else -usd_side
        tt.append(trades(x, at_local(me, (15, 0), 'Europe/London'), at_local(me, (16, 0), 'Europe/London'), side, COST[p]))
    show(f'F4 月末リバランス ({nm})', pd.concat(tt))
