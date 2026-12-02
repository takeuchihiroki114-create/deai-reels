"""日経225 東京日中 ラウンド1 (IS=2013-2016 のみ表示)
k: 0=9:00の5分足, 29=11:25, 30=11:30, 42=12:30, 66=14:30, 71=14:55"""
import sys, numpy as np, pandas as pd
sys.path.insert(0, '../research')
from lib import load, simulate, stats
NB = 72
A = load(sys.argv[1], start_min=540, nb=NB, since='2013-01-01')
O,H,L,C = A['Open'],A['High'],A['Low'],A['Close']; kidx = np.arange(NB)[None, :]
res = []
def run(lbl, sig, **kw):
    t = simulate(A, sig, **kw); s = stats(t, split='2017-01-01', label=lbl); res.append(s[s.set=='IS']); return t
z = lambda: np.zeros_like(C)
pc = A['prevclose']

# J1 ノイズ帯モメンタム（QQQで生き残ったルールをそのまま移植）
mv = np.abs(C / O[:, [0]] - 1); sig_ = pd.DataFrame(mv).shift(1).rolling(14, min_periods=7).mean().values
ub = np.maximum(O[:, [0]], pc[:, None]) * (1 + sig_); lb = np.minimum(O[:, [0]], pc[:, None]) * (1 - sig_)
chk = (kidx % 6 == 5)
def tr(A_, d, j, side):
    if not chk[0, j]: return False
    return C[d, j] < max(ub[d, j], A['vwap'][d, j]) if side > 0 else C[d, j] > min(lb[d, j], A['vwap'][d, j])
s = z(); s[(C > ub) & chk] = 1; s[(C < lb) & chk] = -1
run('J1 ノイズ帯モメンタム', s, trail=tr, one_trade=False)

# J2 寄り30分の向き → 逆張り / 順張りで前場引け(11:30)まで / 大引けまで
r30 = C[:, 5] / O[:, 0] - 1
for nm, sgn in [('逆張り', -1), ('順張り', 1)]:
    s = z(); s[:, 5] = sgn * np.sign(r30)
    run(f'J2 寄り30分の向きに{nm}→前場引け', s, exit_bar=29)
    run(f'J2 寄り30分の向きに{nm}→大引け', s)

# J3 ギャップ（前日15:00→当日寄り）: フェード／順張り、前日終値で利確
gap = O[:, 0] / pc - 1
for th in [0.0, 0.005, 0.01]:
    s = z(); s[:, 0] = np.where(np.abs(gap) > th, -np.sign(gap), 0)
    tg = np.where(s != 0, pc[:, None], np.nan)
    run(f'J3 ギャップ>{th*100:.1f}% フェード', s, target=tg)
    run(f'J3 ギャップ>{th*100:.1f}% 順張り', -s)

# J4 前場の騰落 → 後場 (12:30-15:00)
am = C[:, 29] / O[:, 0] - 1
for th in [0.0, 0.005]:
    for nm, sgn in [('逆張り', -1), ('順張り', 1)]:
        s = z(); s[:, 41] = np.where(np.abs(am) > th, sgn * np.sign(am), 0)
        run(f'J4 前場>{th*100:.1f}% → 後場{nm}', s)
# J4b 前場が下げた日だけ後場で買い（日銀ETF買いの仮説）
for th in [0.0, 0.005, 0.01]:
    s = z(); s[:, 41] = np.where(am < -th, 1, 0)
    run(f'J4b 前場<-{th*100:.1f}% → 後場買い', s)

# J5 引け前30分: 14:30 までの騰落(前日終値比)の向き
r = C[:, 65] / pc - 1
for nm, sgn in [('順張り', 1), ('逆張り', -1)]:
    s = z(); s[:, 65] = sgn * np.sign(r)
    run(f'J5 14:30までの向きに{nm}→大引け', s)

pd.set_option('display.width', 200); print(pd.concat(res).to_string(index=False))

# J6 時間帯ごとの平均リターン (IS)。どの時間帯に偏りがあるかを見る
ret = np.log(C / O)            # 各5分足の始値→終値
isd = A['days'] < '2017-01-01'
m = np.nanmean(ret[isd], 0) * 1e4; se = np.nanstd(ret[isd], 0) / np.sqrt(isd.sum()) * 1e4
slot = [f'{9 + (k*5)//60}:{(k*5)%60:02d}' for k in range(NB)]
df = pd.DataFrame({'slot': slot, 'mean_bp': m.round(2), 't': (m / se).round(2)})
print('\nJ6 時間帯別 平均リターン(IS) |t|>2 のもの'); print(df[df.t.abs() > 2].to_string(index=False))
