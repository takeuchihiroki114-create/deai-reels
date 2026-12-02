"""最終候補の評価: Oanda OOS(2017-2020/05) / Histdata(別ソース) 2011-2012 と 2013-2018"""
import sys, numpy as np, pandas as pd
sys.path.insert(0, '../research')
from lib import load, simulate, stats
NB = 72; P = sys.argv[1]

def rules(A):
    O,H,L,C = A['Open'],A['High'],A['Low'],A['Close']; pc = A['prevclose']; z = lambda: np.zeros_like(C)
    kidx = np.arange(NB)[None, :]
    R = {}
    am = C[:, 29] / O[:, 0] - 1
    s = z(); s[:, 41] = np.where(am < -0.003, -1, 0); R['A 前場下落→後場売り'] = (s, {})
    gap = O[:, 0] / pc - 1
    s = z(); s[:, 0] = np.where(np.abs(gap) <= 0.01, -np.sign(gap), 0); R['B 小ギャップ埋め'] = (s, {})
    mv = np.abs(C / O[:, [0]] - 1); sg = pd.DataFrame(mv).shift(1).rolling(14, min_periods=7).mean().values
    ub = np.maximum(O[:, [0]], pc[:, None]) * (1 + sg); lb = np.minimum(O[:, [0]], pc[:, None]) * (1 - sg)
    chk = (kidx % 6 == 5)
    def tr(A_, d, j, side):
        if not chk[0, j]: return False
        return C[d, j] < max(ub[d, j], A['vwap'][d, j]) if side > 0 else C[d, j] > min(lb[d, j], A['vwap'][d, j])
    s = z(); s[(C > ub) & chk] = 1; s[(C < lb) & chk] = -1
    R['J1 ノイズ帯'] = (s, dict(trail=tr, one_trade=False))
    return R

pd.set_option('display.width', 220)
out = []; keep = {}
A = load(f'{P}_oanda_5m.parquet', start_min=540, nb=NB, since='2013-01-01')
for nm, (s, kw) in rules(A).items():
    for c in [1.0, 2.0]:
        t = simulate(A, s, cost_bp=c, **kw); out.append(stats(t, split='2017-01-01', label=f'{nm} {c:.0f}bp'))
        if c == 1.0: keep[nm] = t
print('=== Oanda  IS=2013-2016 / OOS=2017-2020/05'); print(pd.concat(out).to_string(index=False))

print('\n=== 年別 (Oanda, 1bp, 合計bp/回数)')
print(pd.DataFrame({k: t.groupby(t.date.dt.year).bp.agg(lambda x: f'{x.sum():.0f}/{len(x)}') for k, t in keep.items()}).to_string())

# A と B を同時に運用した場合（同じ日に両方あれば両方持つ = 資金2単位まで）
both = pd.concat([keep['A 前場下落→後場売り'], keep['B 小ギャップ埋め']])
print('\n=== A+B 合算 (1bp)'); print(stats(both, split='2017-01-01', label='A+B').to_string(index=False))
# 両方が同じ日に逆方向になる日はある？
a = keep['A 前場下落→後場売り'].set_index('date').side; b = keep['B 小ギャップ埋め'].set_index('date').side
j = pd.concat([a, b], axis=1, keys=['A', 'B']).dropna(); print(f'  同日に両方シグナル: {len(j)}日 / うち逆方向 {(j.A != j.B).sum()}日')

out = []
for since, until, lbl in [('2011-01-01', '2013-01-01', '2011-12'), ('2013-01-01', '2019-01-01', '2013-18')]:
    H_ = load(f'{P}_hist_5m.parquet', start_min=540, nb=NB, since=since, until=until)
    for nm, (s, kw) in rules(H_).items():
        if nm.startswith('J1'): continue
        t = simulate(H_, s, cost_bp=1.0, **kw); st = stats(t, split='2100-01-01', label=f'{nm} Histdata {lbl}')
        out.append(st[st.set == 'IS'].assign(set='ALL'))
print('\n=== 別ソース Histdata (1bp)'); print(pd.concat(out).to_string(index=False))
for k, t in keep.items(): t.to_csv(f'trades_{k.split()[0]}.csv', index=False)
