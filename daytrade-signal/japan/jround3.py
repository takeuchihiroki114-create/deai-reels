import sys, numpy as np, pandas as pd
sys.path.insert(0, '../research')
from lib import load, simulate, stats
NB = 72
A = load(sys.argv[1], start_min=540, nb=NB, since='2013-01-01')
O,H,L,C = A['Open'],A['High'],A['Low'],A['Close']; pc = A['prevclose']
res = []
def run(lbl, sig, **kw):
    t = simulate(A, sig, **kw); s = stats(t, split='2017-01-01', label=lbl); res.append(s[s.set=='IS']); return t
z = lambda: np.zeros_like(C)
# 無条件のベースライン
s = z(); s[:, 0] = -1; run('B1 毎日 9:05売り→大引け', s)
s = z(); s[:, 41] = -1; run('B2 毎日 後場売り(12:35→大引け)', s)
s = z(); s[:, 0] = 1; run('B3 毎日 9:05買い→大引け', s)
# 条件付き vs ベースライン
am = C[:, 29] / O[:, 0] - 1
for th in [0.002, 0.003, 0.004, 0.005]:
    s = z(); s[:, 41] = np.where(am < -th, -1, 0); run(f'R3a 前場寄り比<-{th*100:.1f}% → 後場売り', s)
    s = z(); s[:, 41] = np.where(am >= -th, -1, 0); run(f'   (対照) それ以外の日に後場売り', s)
gap = O[:, 0] / pc - 1
s = z(); s[:, 0] = np.where(np.abs(gap) <= 0.01, -np.sign(gap), 0); run('R3b ギャップ1%以内 フェード→大引け', s)
s = z(); s[:, 0] = np.where((gap > 0) & (gap <= 0.01), -1, 0); run('R3b 上ギャップ1%以内のみ 売り', s)
s = z(); s[:, 0] = np.where((gap < 0) & (gap >= -0.01), 1, 0); run('R3b 下ギャップ1%以内のみ 買い', s)
pd.set_option('display.width', 200); print(pd.concat(res).to_string(index=False))
