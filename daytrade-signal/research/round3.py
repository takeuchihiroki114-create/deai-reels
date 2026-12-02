import sys, numpy as np, pandas as pd
from lib import load, simulate, stats, NB
from common import features
A = load(sys.argv[1]); O,H,L,C = A['Open'],A['High'],A['Low'],A['Close']; f = features(A)
res = []; kidx = np.arange(NB)[None, :]
def run(lbl, sig, **kw):
    t = simulate(A, sig, **kw); s = stats(t, label=lbl); res.append(s[s.set=='IS']); return t

# 3a 寄り付きの過熱の逆張り(OEF: Opening Exhaustion Fade)
#   条件: 初5分の出来高が過去14日平均のrv倍超 かつ 寄り後に初5分足の高値/安値を終値で抜けた
#   → 逆方向に入る。損切り: その時点の当日高値/安値から first-bar-range 分さらに外。手仕舞い: VWAP 到達 or 引け
hi1 = H[:, [0]]; lo1 = L[:, [0]]; rng = hi1 - lo1
dayH = np.fmax.accumulate(H, 1); dayL = np.fmin.accumulate(L, 1)
for rv in [1.3, 1.5, 2.0]:
    for win in [6, 12]:     # 何本目までの抜けを対象にするか (30分/60分)
        ok = (kidx >= 1) & (kidx < win) & (f['rvol'][:, [0]] > rv)
        s = np.zeros_like(C); s[(C > hi1) & ok] = -1; s[(C < lo1) & ok] = 1
        st = np.where(s < 0, dayH + rng, np.where(s > 0, dayL - rng, np.nan))
        run(f'3a 過熱逆張り rv>{rv} {win*5}分以内 引け決済', s, stop=st)
        if win == 6:
            tg = np.where(s != 0, A['vwap'], np.nan)
            # VWAP はエントリー時点の値で固定
            run(f'3a 過熱逆張り rv>{rv} {win*5}分以内 VWAP利確', s, stop=st, target=tg)

# 3b ノイズ帯の設計
for mult in [1.0, 1.25]:
    ub = np.maximum(O[:, [0]], A['prevclose'][:, None]) * (1 + mult * f['sigma'])
    lb = np.minimum(O[:, [0]], A['prevclose'][:, None]) * (1 - mult * f['sigma'])
    for start, end in [(5, 77), (11, 66)]:
        chk = (kidx % 6 == 5) & (kidx >= start) & (kidx <= end)
        def tr(A_, d, j, side, ub=ub, lb=lb):
            if not (j % 6 == 5): return False
            if side > 0: return C[d, j] < max(ub[d, j], A['vwap'][d, j])
            return C[d, j] > min(lb[d, j], A['vwap'][d, j])
        s = np.zeros_like(C); s[(C > ub) & chk] = 1; s[(C < lb) & chk] = -1
        run(f'3b ノイズ帯 x{mult} {9.5+start*5/60+5/60:.2f}h-{9.5+end*5/60+5/60:.2f}h', s, trail=tr, one_trade=False)

pd.set_option('display.width', 200); print(pd.concat(res).to_string(index=False))
