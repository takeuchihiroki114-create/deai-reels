"""有望だった2つを厳しく検証: E3 FOMC前ドリフト / E12 金のアジア時間"""
import numpy as np, pandas as pd
from elib import Bars, perf, line

FOMC = '/tmp/claude-0/-home-user-deai-reels/2327aba9-301f-5aee-b0fe-244b884d499f/scratchpad/fomc/meetings.parquet'
m = pd.read_parquet(FOMC); m = m[(m.meeting_type == 'scheduled') & m.has_statement]
ANN = pd.DatetimeIndex(pd.to_datetime(m.meeting_end_date)); ANN = ANN[(ANN >= '2005-01-01') & (ANN < '2026-12-02')]
NY = lambda d, h: (pd.DatetimeIndex(d) + pd.Timedelta(hours=h)).tz_localize('America/New_York', ambiguous='NaT', nonexistent='NaT').tz_convert('UTC')

def win24(b, days):
    prev = pd.DatetimeIndex(days) - pd.offsets.BDay(1)
    return pd.Series(b.at(NY(days, 14)) / b.at(NY(prev, 14)) - 1, index=pd.DatetimeIndex(days)).dropna()

def tstat(x): return x.mean() / x.std() * np.sqrt(len(x))

print('================ E3 FOMC 前24時間（前日14:00→当日14:00 ET, コスト前 bp）================')
for src in ['oanda', 'hist']:
    for a in ['spx', 'nas']:
        b = Bars(a, src); r = win24(b, ANN) * 1e4
        # 偽のFOMC日: FOMC の週を除いた 火・水曜（声明は水曜が多い）
        alld = b.days('2005-01-01'); fomc_weeks = set(zip(ANN.isocalendar().year, ANN.isocalendar().week))
        cand = alld[(alld.dayofweek == 2) & ~pd.Series(list(zip(alld.isocalendar().year, alld.isocalendar().week))).isin(fomc_weeks).values]
        pl = win24(b, cand) * 1e4
        for lo, hi in [('2005', '2011'), ('2011', '2019'), ('2019', '2027')]:
            x = r[(r.index >= lo) & (r.index < hi)]; p = pl[(pl.index >= lo) & (pl.index < hi)]
            if len(x) < 5: continue
            xt = x.drop(x.abs().nlargest(3).index)
            # 偽日との差の検定 (Welch)
            dt = (x.mean() - p.mean()) / np.sqrt(x.var() / len(x) + p.var() / len(p))
            print(f'  {src:5} {a} {lo}-{int(hi)-1}: FOMC {len(x):>3}回 平均{x.mean():+6.1f}bp t={tstat(x):+.2f} 勝率{(x>0).mean()*100:3.0f}% '
                  f'| 上位3回を除く {xt.mean():+6.1f}bp t={tstat(xt):+.2f} | 偽の水曜 {p.mean():+5.1f}bp → 差のt={dt:+.2f}')
b = Bars('spx'); r = win24(b, ANN) * 1e4
print('  S&P500 年別 平均bp:', ' '.join(f'{y}:{v:+.0f}' for y, v in r.groupby(r.index.year).mean().items()))

print('\n================ E12 金: アジア時間だけ買い（コスト込み・バイ&ホールド比）================')
for src in ['oanda', 'hist']:
    for a in (['gold', 'silver'] if src == 'oanda' else ['gold', 'silver']):
        try: b = Bars(a, src)
        except Exception as e: print('  skip', a, src, e); continue
        d = b.days('2005-01-01' if src == 'oanda' else '2010-01-01'); d = d[d.dayofweek < 5]
        U = lambda dd, h: (pd.DatetimeIndex(dd) + pd.Timedelta(hours=h)).tz_localize('UTC')
        close_bh = pd.Series(b.at(U(d, 21)), index=d)
        bh = close_bh.pct_change().dropna()
        for h0, nm in [(-2, '22→07UTC'), (-1, '23→07UTC'), (0, '00→07UTC')]:
            r = pd.Series(b.at(U(d, 7)) / b.at(U(d, h0)) - 1, index=d).dropna()
            net = r - 2 * b.cost / 1e4
            print(line(f'{src} {a} アジア {nm}', perf(net, bench=bh), True))
        # 参考: ロンドン〜NY (07→21UTC)
        r2 = pd.Series(b.at(U(d, 21)) / b.at(U(d, 7)) - 1, index=d).dropna() - 2 * b.cost / 1e4
        print(line(f'{src} {a} 07→21UTC(参考)', perf(r2, bench=bh), True))
b = Bars('gold'); d = b.days('2005-01-01'); d = d[d.dayofweek < 5]
U = lambda dd, h: (pd.DatetimeIndex(dd) + pd.Timedelta(hours=h)).tz_localize('UTC')
r = (pd.Series(b.at(U(d, 7)) / b.at(U(d, -1)) - 1, index=d).dropna() - 2e-4) * 1e4
print('  金 23→07UTC 年別 合計bp:', ' '.join(f'{y}:{v:+.0f}' for y, v in r.groupby(r.index.year).sum().items()))
