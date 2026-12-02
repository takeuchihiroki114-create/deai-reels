"""事前登録した候補 C1-C4 を OOS (2019-) で一度だけ評価。コスト 1倍 / 2倍、年別"""
import sys, os, numpy as np, pandas as pd, jpholiday
from fxlib import load, Px, trades, summarize, fmt, local_days, at_local, COST, SPLIT
from fround1_utils import is_gotobi

D = sys.argv[1]; SRC = os.path.basename(D.rstrip('/')); IS0 = '2010-01-01'; END = '2026-12-31'
P = {}
def px(p):
    if p not in P: P[p] = Px(load(f'{D}/{p}.parquet'))
    return P[p]

def c1(cm, month_end=True):
    x = px('usdjpy'); days = local_days(x, 'Asia/Tokyo', IS0, END); days = days[[not jpholiday.is_holiday(d) for d in days]]
    dd = days[is_gotobi(days)]
    if not month_end:
        me = np.array([any(c.is_month_end for c in pd.date_range(d, d + pd.Timedelta(days=3)) if c.month == d.month) for d in dd])
        dd = dd[~me]
    return trades(x, at_local(dd, (7, 0), 'Asia/Tokyo'), at_local(dd, (9, 55), 'Asia/Tokyo'), np.ones(len(dd)), COST['usdjpy'] * cm)

def c2(cm):
    out = []
    for p in ['usdjpy', 'eurjpy']:
        x = px(p); days = local_days(x, 'Europe/London', IS0, END); rows = []
        a0, a1 = at_local(days, (0, 0), 'Europe/London'), at_local(days, (7, 0), 'Europe/London')
        b1, ex = at_local(days, (11, 0), 'Europe/London'), at_local(days, (16, 0), 'Europe/London')
        for i, d in enumerate(days):
            if pd.isna(a0[i]) or pd.isna(ex[i]) or pd.isna(b1[i]): continue
            i0, i1 = x.window(a0[i], a1[i]); j1, _ = x.window(b1[i], b1[i]); k1, _ = x.window(ex[i], ex[i])
            if i1 - i0 < 200 or k1 <= j1: continue
            hi, lo = x.h[i0:i1].max(), x.l[i0:i1].min()
            for j in range(i1, j1):
                if x.c[j] > hi or x.c[j] < lo:
                    side = 1 if x.c[j] > hi else -1; ep = x.c[j]; stop = lo if side > 0 else hi; xp = x.c[k1 - 1]
                    path = x.l[j + 1:k1] if side > 0 else x.h[j + 1:k1]
                    if (path <= stop).any() if side > 0 else (path >= stop).any(): xp = stop
                    rows.append((d, side, side * (xp / ep - 1) * 1e4 - 2 * COST[p] * cm)); break
        out.append(pd.DataFrame(rows, columns=['date', 'side', 'bp']))
    return pd.concat(out)

def c3(cm):
    spx = px('spxusd'); out = []
    for p in ['eurusd', 'gbpusd', 'audusd', 'nzdusd', 'usdjpy', 'usdcad', 'usdchf']:
        x = px(p); days = local_days(x, 'Europe/London', IS0, END)
        s = pd.Series(days, index=days); me = pd.DatetimeIndex(s.groupby([days.year, days.month]).max().values)
        prev_me, me = me[:-1], me[1:]
        mtd = spx.at(at_local(me, (14, 55), 'Europe/London')) / spx.at(at_local(prev_me, (16, 0), 'Europe/London')) - 1
        usd = np.where(mtd > 0, -1, np.where(mtd < 0, 1, 0))
        side = usd if p in ('usdjpy', 'usdcad', 'usdchf') else -usd
        out.append(trades(x, at_local(me, (15, 0), 'Europe/London'), at_local(me, (16, 0), 'Europe/London'), side, COST[p] * cm))
    return pd.concat(out)

def c4(cm):
    out = []
    for p, h0, h1, side in [('eurusd', 10, 12, -1), ('usdchf', 10, 12, 1), ('usdjpy', 2, 3, -1), ('eurusd', 2, 3, 1)]:
        x = px(p); days = local_days(x, 'UTC', IS0, END)
        e = (days + pd.Timedelta(hours=h0)).tz_localize('UTC'); xx = (days + pd.Timedelta(hours=h1)).tz_localize('UTC')
        out.append(trades(x, e, xx, np.full(len(days), side), COST[p] * cm))
    return pd.concat(out)

RULES = {'C1 五十日 7:00→9:55 ★本命': lambda cm: c1(cm), 'C1b 月末以外の五十日': lambda cm: c1(cm, False),
         'C2 円絡みアジアレンジ順張り': c2, 'C3 月末リバランス': c3, 'C4 時間帯(ドル買い/売り)': c4}
print(f'===== {SRC} =====')
yearly = {}
for nm, fn in RULES.items():
    for cm in [1, 2]:
        t = fn(cm); t = t[t.date >= IS0]
        print(f'{nm:<28} コスト{cm}倍  {fmt(summarize(t))}')
        if cm == 1:
            yearly[nm] = t.groupby(t.date.dt.year).bp.sum().round(0)
            t.to_csv(f'trades_{nm.split()[0]}_{SRC}.csv', index=False)
print('\n年別 合計bp (コスト1倍)'); print(pd.DataFrame(yearly).fillna(0).astype(int).to_string())
