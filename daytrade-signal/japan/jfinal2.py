"""本命 (事前登録): 最初5分 >1.5σ 順張り → 10:00 決済。OOS: Oanda 2017-2020/05, Histdata 2017-2018"""
import sys, numpy as np, pandas as pd
sys.path.insert(0, '../research')
from lib import load, simulate, stats
from jround5 import thrust
NB = 72; P = sys.argv[1]
pd.set_option('display.width', 220)
for src, since in [('oanda', '2013-01-01'), ('hist', '2011-01-01')]:
    A = load(f'{P}_{src}_5m.parquet', start_min=540, nb=NB, since=since)
    out = []
    for k, eb, en in [(1.5, 11, '10:00 ★本命'), (1.0, 11, '10:00'), (2.0, 11, '10:00'), (1.5, 17, '10:30'), (1.0, 17, '10:30')]:
        for c in ([1.0, 2.0] if '本命' in en else [1.0]):
            t = simulate(A, thrust(A, 1, k), cost_bp=c, exit_bar=eb)
            out.append(stats(t, split='2017-01-01', label=f'{src} >{k}σ→{en} {c:.0f}bp'))
            if '本命' in en and c == 1.0:
                t.to_csv(f'trades_OT_{src}.csv', index=False); main = t
    print(pd.concat(out).to_string(index=False))
    print('  年別(本命1bp):', main.groupby(main.date.dt.year).bp.agg(lambda x: f'{x.sum():.0f}/{len(x)}').to_dict())
    print('  買い/売り別:', main.groupby('side').bp.agg(['count', 'mean']).round(2).to_dict('index'))
