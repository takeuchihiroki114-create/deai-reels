import sys, numpy as np, pandas as pd
from lib import load, simulate, stats, NB
from common import features
A = load(sys.argv[1]); O,H,L,C = A['Open'],A['High'],A['Low'],A['Close']; f = features(A)
res = []; kidx = np.arange(NB)[None, :]
def run(lbl, sig, **kw):
    t = simulate(A, sig, **kw); s = stats(t, label=lbl); res.append(s[s.set=='IS']); return t

# 2a ORB だまし逆張り: 30分レンジを一度終値で抜けた後、レンジ内に戻ったら逆張り。
hi = np.nanmax(H[:, :6], 1)[:, None]; lo = np.nanmin(L[:, :6], 1)[:, None]; mid = (hi + lo) / 2
brkU = np.maximum.accumulate(np.nan_to_num(C > hi) * (kidx >= 6), 1) > 0
brkD = np.maximum.accumulate(np.nan_to_num(C < lo) * (kidx >= 6), 1) > 0
extH = np.fmax.accumulate(np.where(kidx >= 6, H, np.nan), 1); extL = np.fmin.accumulate(np.where(kidx >= 6, L, np.nan), 1)
sig = np.zeros_like(C)
sig[brkU & (C < hi) & ~brkD] = -1; sig[brkD & (C > lo) & ~brkU] = 1
for tg_lbl, tgt in [('中値', mid), ('反対側', None)]:
    tg = np.where(sig > 0, mid if tgt is not None else hi, np.where(sig < 0, mid if tgt is not None else lo, np.nan))
    st = np.where(sig > 0, extL, np.where(sig < 0, extH, np.nan))
    run(f'2a ORBだまし逆張り 利確={tg_lbl}', sig, stop=st, target=tg)

# 2b 出来高が多い日のORB(5分)
hi1 = H[:, [0]]; lo1 = L[:, [0]]
for rv in [1.5, 2.0, 3.0]:
    s = np.zeros_like(C); ok = (kidx >= 1) & (f['rvol'][:, [0]] > rv)
    s[(C > hi1) & ok] = 1; s[(C < lo1) & ok] = -1
    st = np.where(s > 0, lo1, np.where(s < 0, hi1, np.nan))
    run(f'2b ORB5分 初5分出来高>{rv}倍', s, stop=st)

# 2c ノイズ帯 30分判定 + フィルタ
chk = (kidx % 6 == 5) & (kidx >= 5)
def tr(A_, d, j, side):
    if not chk[0, j]: return False
    if side > 0: return C[d, j] < max(f['ub'][d, j], A['vwap'][d, j])
    return C[d, j] > min(f['lb'][d, j], A['vwap'][d, j])
for lbl, cond in [('なし', np.ones_like(C, bool)),
                  ('累積出来高>1.0倍', f['rvol'] > 1.0), ('累積出来高>1.3倍', f['rvol'] > 1.3),
                  ('ボラ比>1', (f['volratio'] > 1)[:, None] & np.ones_like(C, bool)),
                  ('ボラ比<1', (f['volratio'] < 1)[:, None] & np.ones_like(C, bool))]:
    s = np.zeros_like(C); s[(C > f['ub']) & chk & cond] = 1; s[(C < f['lb']) & chk & cond] = -1
    run(f'2c ノイズ帯30分 {lbl}', s, trail=tr, one_trade=False)

# 2d 引け前モメンタム: 前日終値→15:30 の騰落が大きい日だけ, その向きに引けまで
r = C[:, 71] / A['prevclose'] - 1
for th in [0.0, 0.5, 1.0]:
    s = np.zeros_like(C); m = np.abs(r) > th * f['vol20']
    s[:, 71] = np.where(m, np.sign(r), 0)
    run(f'2d 15:30までの騰落>{th}σ → 引けまで順張り', s)

pd.set_option('display.width', 200); print(pd.concat(res).to_string(index=False))
