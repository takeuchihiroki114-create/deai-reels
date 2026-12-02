"""E5 時系列モメンタム / E8 資産間モメンタム / E11 暗号資産モメンタム（論文どおりのパラメータ）"""
import glob, os, numpy as np, pandas as pd
from elib import Bars, ASSETS, perf, line, U30

names = [a for a in ASSETS if os.path.exists(f'{U30}/{ASSETS[a][0]}_30m.parquet')]
px = {}
for a in names:
    b = Bars(a); d = b.days('2004-01-01'); d = d[d.dayofweek < 5]
    t = (pd.DatetimeIndex(d) + pd.Timedelta(hours=21)).tz_localize('UTC')
    s = pd.Series(b.at(t, tol=120), index=d).dropna()
    s = s[s > 0]
    # 異常値: 前日比 ±40% 超（データの誤り）を除外
    r = s.pct_change(); s = s[~(r.abs() > 0.4)]
    px[a] = s
P = pd.DataFrame(px).sort_index(); R = P.pct_change(fill_method=None)
cost = pd.Series({a: ASSETS[a][4] / 1e4 for a in names})
kind = pd.Series({a: ASSETS[a][5] for a in names})
print('銘柄数', len(names), '/ 区分:', kind.value_counts().to_dict())

vol = R.ewm(com=60, min_periods=60).std() * np.sqrt(252)          # 事前のボラ推定（MOP 2012）
me = R.groupby([R.index.year, R.index.month]).tail(1).index         # 各月の最終営業日

def run(signal_at_me, label, bench=None, scale=0.40):
    """signal_at_me: 月末ごとの -1..+1 の DataFrame → 翌月保有。コスト込み日次ポートフォリオ損益"""
    w = (signal_at_me * scale / vol.loc[me]).clip(-3, 3)             # 1銘柄あたりの建玉上限 3倍
    W = w.reindex(R.index).ffill().shift(1)                          # 月末に決めて翌日から保有
    n = W.notna().sum(axis=1).replace(0, np.nan)
    gross = (W * R).sum(axis=1) / n
    tc = (W.diff().abs() * cost).sum(axis=1) / n
    pnl = (gross - tc).dropna()
    pnl = pnl[pnl.index >= '2006-01-01']
    o = perf(pnl, bench=bench)
    print(line(label, o, bench is not None))
    return pnl

lr = np.log(P)
ret12 = (lr - lr.shift(252)).loc[me]
sig12 = np.sign(ret12)
long_only = run(sig12.abs().where(sig12.notna()), '比較: 全銘柄 同リスクで買い持ち')
print('--- E5 時系列モメンタム ---')
run(sig12, 'TSMOM 12か月 (全銘柄)', bench=long_only)
blend = (np.sign((lr - lr.shift(21)).loc[me]) + np.sign((lr - lr.shift(63)).loc[me]) + sig12) / 3
run(blend, 'TSMOM 1・3・12か月平均 (全銘柄)', bench=long_only)
for k in ['equity', 'bond', 'commodity', 'fx', 'crypto']:
    cols = kind[kind == k].index
    if len(cols) == 0: continue
    s = sig12.copy(); s.loc[:, ~s.columns.isin(cols)] = np.nan
    run(s, f'  TSMOM 12か月 {k} ({len(cols)}銘柄)')

print('--- E8 資産間モメンタム (12-1か月, 上位1/3買い 下位1/3売り) ---')
m121 = (lr.shift(21) - lr.shift(252)).loc[me]
rk = m121.rank(axis=1, pct=True)
xs = pd.DataFrame(np.where(rk > 2 / 3, 1.0, np.where(rk <= 1 / 3, -1.0, 0.0)), index=rk.index, columns=rk.columns).where(m121.notna())
run(xs, '資産間モメンタム (全銘柄)', bench=long_only)

print('--- E11 暗号資産: 過去4週間の向きに1週間（週末=金曜21UTCで判断）---')
for a in ['btc', 'eth']:
    if a not in P: continue
    s = P[a].dropna(); fri = s[s.index.dayofweek == 4]
    sig = np.sign(np.log(fri).diff(4))
    wk = fri.pct_change().shift(-1)                                    # 翌週の騰落
    pos = sig
    pnl = (pos * wk - pos.diff().abs().fillna(1) * cost[a]).dropna()
    bhw = wk.dropna()
    for nm, x, bx in [('IS', pnl[pnl.index < '2019'], bhw[bhw.index < '2019']), ('OOS', pnl[pnl.index >= '2019'], bhw[bhw.index >= '2019'])]:
        if len(x) < 20: print(f'  {a} {nm}: データ不足'); continue
        sh = x.mean() / x.std() * np.sqrt(52); bsh = bx.mean() / bx.std() * np.sqrt(52)
        lo = (sig.clip(lower=0) * wk - sig.clip(lower=0).diff().abs().fillna(1) * cost[a]).dropna()
        lo = lo[(lo.index >= x.index.min()) & (lo.index <= x.index.max())]
        print(f'  {a} {nm} {x.index.min().date()}〜: 週{len(x)} 売買あり Sh{sh:+.2f} / 上昇時だけ買い Sh{lo.mean()/lo.std()*np.sqrt(52):+.2f} / 買い持ち Sh{bsh:+.2f}')
