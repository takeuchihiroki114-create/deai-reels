"""ラウンド4: 仕組みに理由がある仮説。合格条件 = 2つのデータ元の IS 両方でプラス
IS: Oanda 2013-2016 / Histdata 2011-2016   (OOS は後で一度だけ)"""
import sys, numpy as np, pandas as pd
sys.path.insert(0, '../research')
from lib import load, simulate, stats
NB = 72; P = sys.argv[1]

def gotobi(days):
    days = pd.DatetimeIndex(days); g = np.zeros(len(days), bool)
    for i, d in enumerate(days):
        nxt = days[i + 1] if i + 1 < len(days) else d + pd.Timedelta(days=1)
        for x in pd.date_range(d, nxt - pd.Timedelta(days=1)):
            if x.day in (5, 10, 15, 20, 25) or x.is_month_end: g[i] = True
    return g

def rules(A):
    O,H,L,C = A['Open'],A['High'],A['Low'],A['Close']; z = lambda: np.zeros_like(C); R = {}
    g = gotobi(A['days'])
    for ex, ex_nm in [(10, '9:55'), (5, '9:30')]:
        s = z(); s[:, 0] = np.where(g, 1, 0); R[f'G 五十日 9:05買い→{ex_nm}'] = (s, dict(exit_bar=ex))
        s = z(); s[:, 0] = np.where(~g, 1, 0); R[f'  (対照) 五十日以外 9:05買い→{ex_nm}'] = (s, dict(exit_bar=ex))
    lunch = C[:, 41] / C[:, 29] - 1           # 11:30 → 12:30
    for th in [0.0, 0.002]:
        s = z(); s[:, 41] = np.where(np.abs(lunch) > th, -np.sign(lunch), 0)
        R[f'L 昼の動き>{th*100:.1f}%を後場寄りで逆張り→13:00'] = (s, dict(exit_bar=47))
        R[f'L 昼の動き>{th*100:.1f}%を後場寄りで順張り→大引け'] = (-s, {})
    r5 = C[:, 0] / O[:, 0] - 1
    for th in [0.0, 0.003]:
        s = z(); s[:, 0] = np.where(np.abs(r5) > th, -np.sign(r5), 0)
        R[f'O 最初の5分>{th*100:.1f}%を逆張り→9:30'] = (s, dict(exit_bar=5))
        R[f'O 最初の5分>{th*100:.1f}%を逆張り→10:00'] = (s, dict(exit_bar=11))
    return R

rows = {}
for src, since, until in [('oanda', '2013-01-01', '2017-01-01'), ('hist', '2011-01-01', '2017-01-01')]:
    A = load(f'{P}_{src}_5m.parquet', start_min=540, nb=NB, since=since, until=until)
    for nm, (s, kw) in rules(A).items():
        t = simulate(A, s, cost_bp=1.0, **kw); st = stats(t, split='2100-01-01').iloc[0]
        rows.setdefault(nm, {})[src] = f"n={st.n:>4} {st.avg_bp:+6.2f}bp t={st.t:+5.2f}"
print(pd.DataFrame(rows).T.to_string())
