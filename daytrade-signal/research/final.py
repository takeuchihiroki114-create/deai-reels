"""最終候補を OOS(2021-01〜2024-01) で一度だけ評価。年別・コスト別・ランダム比較も出す"""
import sys, numpy as np, pandas as pd
from lib import load, simulate, stats, NB
from common import features
A = load(sys.argv[1]); O,H,L,C = A['Open'],A['High'],A['Low'],A['Close']; f = features(A)
kidx = np.arange(NB)[None, :]; chk = (kidx % 6 == 5) & (kidx >= 5)
def tr(A_, d, j, side):
    if not chk[0, j]: return False
    if side > 0: return C[d, j] < max(f['ub'][d, j], A['vwap'][d, j])
    return C[d, j] > min(f['lb'][d, j], A['vwap'][d, j])
def nb(cond):
    s = np.zeros_like(C); s[(C > f['ub']) & chk & cond] = 1; s[(C < f['lb']) & chk & cond] = -1; return s
ones = np.ones_like(C, bool)
cands = {
  'C1 ノイズ帯(基本)': lambda c: simulate(A, nb(ones), trail=tr, one_trade=False, cost_bp=c),
  'C2 ノイズ帯+ボラ比>1': lambda c: simulate(A, nb((f['volratio'] > 1)[:, None] & ones), trail=tr, one_trade=False, cost_bp=c),
}
hi1 = H[:, [0]]; lo1 = L[:, [0]]; rng = hi1 - lo1
dayH = np.fmax.accumulate(H, 1); dayL = np.fmin.accumulate(L, 1)
ok = (kidx >= 1) & (kidx < 6) & (f['rvol'][:, [0]] > 1.5)
s3 = np.zeros_like(C); s3[(C > hi1) & ok] = -1; s3[(C < lo1) & ok] = 1
st3 = np.where(s3 < 0, dayH + rng, np.where(s3 > 0, dayL - rng, np.nan)); tg3 = np.where(s3 != 0, A['vwap'], np.nan)
cands['C3 寄り過熱逆張り'] = lambda c: simulate(A, s3, stop=st3, target=tg3, cost_bp=c)

out = []; trades = {}
for k, fn in cands.items():
    for c in [1.0, 2.0]:
        t = fn(c); out.append(stats(t, label=f'{k} cost{c:.0f}bp'))
        if c == 1.0: trades[k] = t
pd.set_option('display.width', 200); print(pd.concat(out).to_string(index=False))

print('\n年別 (cost1bp, 合計bp / トレード数)')
yr = pd.DataFrame({k: t.groupby(t.date.dt.year).bp.agg(lambda x: f'{x.sum():.0f}/{len(x)}') for k, t in trades.items()})
print(yr.to_string())

# ランダム比較: C1 と同じ日・同じ保有時間で売買方向だけランダム → 1000回
t = trades['C1 ノイズ帯(基本)']; rng_ = np.random.default_rng(0)
gross = (t.xp / t.ep - 1).values * 1e4 * t.side.values
real = gross.mean()
sims = [(gross * t.side.values * rng_.choice([-1, 1], len(t)) * t.side.values).mean() for _ in range(2000)]
# 上式: 方向をランダムに入れ替えた場合のグロス平均
sims = [((t.xp / t.ep - 1).values * 1e4 * rng_.choice([-1, 1], len(t))).mean() for _ in range(2000)]
print(f'\nC1 方向ランダム化テスト: 実際のグロス平均 {real:.2f}bp, ランダム平均 {np.mean(sims):.2f}bp, p値 {np.mean(np.array(sims) >= real):.4f}')
for k, t in trades.items(): t.to_csv(f'trades_{k.split()[0]}.csv', index=False)
