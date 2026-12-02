"""バイナリー: 見せかけの検査。①エントリー1分遅れ ②NYクローズ前後(UTC20-23時)除外 ③別ソース"""
import sys, os, numpy as np, pandas as pd
from fxlib import load, SPLIT
from fbinary import signals, PAIRS
D = sys.argv[1]; SRC = os.path.basename(D.rstrip('/')); IS0, END = '2010-01-01', '2026-12-31'
KEEP = ['BB(20,3)外→逆張り', '急変(3σ)→逆張り', 'RSI<20→High / >80→Low', 'BB(20,2)外→逆張り']
rows = []
for tf, h_min in [(1, 5), (5, 15)]:
    for p in PAIRS:
        df1 = load(f'{D}/{p}.parquet')[IS0:END].close
        s = df1.resample(f'{tf}min').last().dropna(); c = s.values; t = s.index
        S = {k: v for k, v in signals(c).items() if k in KEEP}
        c1 = df1.values; t1 = df1.index.as_unit('s').asi8 // 60     # 1分足でエントリー/判定価格を引く
        tm = t.as_unit('s').asi8 // 60 + tf                          # シグナル足の終了時刻(分)
        def price_at(q):
            i = np.searchsorted(t1, q, side='left') - 1; ok = (i >= 0) & (q - t1[np.clip(i, 0, None)] <= 1)
            out = np.full(len(q), np.nan); out[ok] = c1[i[ok]]; return out
        hour = t.hour.values
        for delay in [0, 1]:
            pe = price_at(tm + delay); pxp = price_at(tm + delay + h_min); move = np.sign(pxp - pe)
            for excl in [False, True]:
                hm = ~np.isin(hour, [20, 21, 22, 23]) if excl else np.ones(len(t), bool)
                for nm, sig in S.items():
                    m = (sig != 0) & np.isfinite(move) & hm
                    win = move[m] == sig[m]; per = t[m] < SPLIT
                    rows.append((tf, h_min, delay, excl, nm, p, per.sum(), win[per].sum(), (~per).sum(), win[~per].sum()))
R = pd.DataFrame(rows, columns=['tf', 'h', 'delay', 'excl', 'sig', 'pair', 'n_is', 'w_is', 'n_oos', 'w_oos'])
g = R.groupby(['tf', 'h', 'sig', 'delay', 'excl'])[['n_is', 'w_is', 'n_oos', 'w_oos']].sum()
g['IS%'] = (g.w_is / g.n_is * 100).round(2); g['OOS%'] = (g.w_oos / g.n_oos * 100).round(2)
pd.set_option('display.width', 200)
print(f'===== {SRC}  delay=エントリー遅れ(分) excl=UTC20-23時除外 / 損益分岐 54.05%(1.85倍) =====')
print(g[['n_oos', 'IS%', 'OOS%']].to_string())
