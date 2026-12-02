"""ラウンド1: 代表的な日中の仮説を素の形で比べる（IS=2014-2020 のみ表示）"""
import sys, numpy as np, pandas as pd
from lib import load, simulate, stats, NB
A = load(sys.argv[1]); O,H,L,C = A['Open'],A['High'],A['Low'],A['Close']; D = O.shape[0]
res = []
def run(lbl, sig, **kw):
    t = simulate(A, sig, **kw); s = stats(t, label=lbl); res.append(s[s.set=='IS'])

# H1 オープニングレンジ・ブレイクアウト (ORB) : 最初のmバーの高安を終値で抜けた方向へ。損切りは反対側。
for m in [1, 3, 6]:
    hi = np.nanmax(H[:, :m], 1)[:, None]; lo = np.nanmin(L[:, :m], 1)[:, None]
    sig = np.zeros_like(C); k = np.arange(NB)[None, :] >= m - 1 + 1
    sig[(C > hi) & k] = 1; sig[(C < lo) & k] = -1
    st = np.where(sig > 0, lo, np.where(sig < 0, hi, np.nan))
    run(f'H1 ORB {m*5}分 stop=反対側', sig, stop=st)
    # 1本目の向きでそのまま入る版（Zarattini 2023 型: 5分足の陰陽方向に入る）
    if m == 1:
        sig2 = np.zeros_like(C); sig2[:, 0] = np.sign(C[:, 0] - O[:, 0])
        st2 = np.where(sig2 > 0, lo, np.where(sig2 < 0, hi, np.nan))
        run('H1b 初5分足の方向 stop=反対側', sig2, stop=st2)

# H2 日中モメンタム: 前日終値→10:00 の騰落の向きに 15:30 から引けまで
r0 = C[:, 5] / A['prevclose'] - 1
sig = np.zeros_like(C); sig[:, 71] = np.sign(r0)   # 15:25バー終値で判定→15:30始値
run('H2 朝30分の向き→最後30分', sig)

# H3 VWAP乖離の逆張り: 乖離が直近の日中ボラのk倍超で逆張り, VWAP回帰で利確
ret1 = np.diff(np.log(C), axis=1, prepend=np.nan)
for kk in [1.5, 2.5]:
    vol = np.nanstd(ret1[:, :], 1)  # 当日ボラは先読み→代わりに前日までの20日平均を使う
    vol = pd.Series(vol).shift(1).rolling(20).mean().values[:, None]
    z = np.log(C / A['vwap']) / (vol * np.sqrt(np.arange(1, NB + 1)))[:]
    sig = np.zeros_like(C); ok = np.arange(NB)[None, :] >= 6
    sig[(z > kk) & ok] = -1; sig[(z < -kk) & ok] = 1
    tgt = np.where(sig != 0, A['vwap'], np.nan)
    st = np.where(sig > 0, C * (1 - 3 * vol * 4), np.where(sig < 0, C * (1 + 3 * vol * 4), np.nan))
    run(f'H3 VWAP逆張り z>{kk}', sig, stop=st, target=tgt)

# H4 ギャップ: 寄りで前日終値からのギャップの逆に入る(フェード) / 同方向
gap = O[:, 0] / A['prevclose'] - 1
for th in [0.003, 0.006]:
    sig = np.zeros_like(C); sig[:, 0] = np.where(np.abs(gap) > th, -np.sign(gap), 0)
    # 1本目終値で判定ではなく寄り直後入りが理想だが, 保守的に2本目始値で入る
    tgt = np.where(sig != 0, A['prevclose'][:, None], np.nan)
    run(f'H4 ギャップ>{th*100:.1f}% フェード→前日終値', sig, target=tgt)
    run(f'H4b ギャップ>{th*100:.1f}% 順張り', -sig)

# H5 ノイズ帯モメンタム (Zarattini/Aziz/Barbon 2024 型)
mv = np.abs(C / O[:, [0]] - 1)                              # 寄りからの絶対変化
sigma = pd.DataFrame(mv).shift(1).rolling(14).mean().values  # 同時刻の過去14日平均
ub = np.maximum(O[:, [0]], A['prevclose'][:, None]) * (1 + sigma)
lb = np.minimum(O[:, [0]], A['prevclose'][:, None]) * (1 - sigma)
for step in [1, 6]:   # 判定間隔: 5分ごと / 30分ごと
    chk = (np.arange(NB)[None, :] % step == step - 1) & (np.arange(NB)[None, :] >= 5)
    sig = np.zeros_like(C); sig[(C > ub) & chk] = 1; sig[(C < lb) & chk] = -1
    def tr(A_, d, j, side, chk=chk):
        if not chk[0, j]: return False
        if side > 0: return C[d, j] < max(ub[d, j], A['vwap'][d, j])
        return C[d, j] > min(lb[d, j], A['vwap'][d, j])
    run(f'H5 ノイズ帯ブレイク 判定{step*5}分', sig, trail=tr, one_trade=False)

pd.set_option('display.width', 200); print(pd.concat(res).to_string(index=False))
