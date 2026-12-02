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

# R2a 前場の向き → 後場(12:30 始値で入り大引けまで)
for base_nm, am in [('寄り比', C[:, 29] / O[:, 0] - 1), ('前日比', C[:, 29] / pc - 1)]:
    for th in [0.0, 0.003, 0.006, 0.01]:
        s = z(); s[:, 41] = np.where(am > th, 1, 0); run(f'R2a 前場{base_nm}>+{th*100:.1f}% → 後場買い', s)
        s = z(); s[:, 41] = np.where(am < -th, -1, 0); run(f'R2a 前場{base_nm}<-{th*100:.1f}% → 後場売り', s)

# R2b ギャップを大引けまでフェード (利確なし)
gap = O[:, 0] / pc - 1
for lo_, hi_ in [(0, .003), (.003, .006), (.006, .01), (.01, 1)]:
    s = z(); m = (np.abs(gap) > lo_) & (np.abs(gap) <= hi_); s[:, 0] = np.where(m, -np.sign(gap), 0)
    run(f'R2b ギャップ{lo_*100:.1f}-{hi_*100:.1f}% フェード→大引け', s)
# R2c 寄り30分がギャップ方向に伸びた日は順張り / 戻した日はフェード
r30 = C[:, 5] / O[:, 0] - 1
m = np.abs(gap) > 0.003
s = z(); s[:, 5] = np.where(m & (np.sign(r30) == np.sign(gap)), np.sign(gap), 0); run('R2c ギャップ方向に伸びた→順張り', s)
s = z(); s[:, 5] = np.where(m & (np.sign(r30) != np.sign(gap)), -np.sign(gap), 0); run('R2c ギャップを戻し始めた→フェード', s)
pd.set_option('display.width', 200); print(pd.concat(res).to_string(index=False))
