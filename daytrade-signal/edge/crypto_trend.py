"""暗号資産のトレンドフィルター: 過去N週間が上昇なら翌週保有、下落なら現金。買い持ちと比較（アルファ・DD・コスト感度）"""
import numpy as np, pandas as pd
from elib import Bars
def weekly(a):
    b = Bars(a); d = b.days('2015-01-01'); t = (pd.DatetimeIndex(d) + pd.Timedelta(hours=21)).tz_localize('UTC')
    s = pd.Series(b.at(t, tol=120), index=d).dropna(); s = s[s.index.dayofweek == 4]
    return s[~(s.pct_change().abs() > 0.6)]
def stats(x, per=52):
    eq = (1 + x).cumprod(); return x.mean() * per * 100, x.mean() / x.std() * np.sqrt(per), (eq / eq.cummax() - 1).min() * 100
for a in ['btc', 'eth']:
    s = weekly(a); wk = s.pct_change().shift(-1)
    for N in [2, 4, 8]:
        for c in [10, 20]:
            pos = (np.log(s).diff(N) > 0).astype(float)
            pnl = (pos * wk - pos.diff().abs().fillna(pos) * c / 1e4).dropna(); bh = wk.reindex(pnl.index)
            X = np.c_[np.ones(len(bh)), bh.values]; beta, *_ = np.linalg.lstsq(X, pnl.values, rcond=None)
            res = pnl.values - X @ beta; se = np.sqrt(res.var(ddof=2) * np.linalg.inv(X.T @ X)[0, 0])
            out = []
            for nm, x, y in [('全期間', pnl, bh), ('2019-', pnl[pnl.index >= '2019'], bh[bh.index >= '2019']), ('2022-', pnl[pnl.index >= '2022'], bh[bh.index >= '2022'])]:
                a1, s1, d1 = stats(x); a2, s2, d2 = stats(y)
                out.append(f'{nm} 戦略 年{a1:+4.0f}% Sh{s1:.2f} DD{d1:4.0f}% / 買持 Sh{s2:.2f} DD{d2:4.0f}%')
            print(f'{a} 過去{N}週 コスト{c}bp 保有{pos.mean()*100:3.0f}% α t={beta[0]/se:+.2f} | ' + ' | '.join(out))
