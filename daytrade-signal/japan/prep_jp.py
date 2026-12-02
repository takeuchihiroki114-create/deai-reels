"""日経225 CFD 1分足 → 東京の日中 9:00-15:00 JST の 5分足 (日 x 72本)
oanda: UTC タイムスタンプ / histdata: EST(夏時間なし, UTC-5) タイムスタンプ。どちらもバーの開始時刻。
"""
import sys, glob, os, numpy as np, pandas as pd, jpholiday
raw, out = sys.argv[1], sys.argv[2]

def load_oanda():
    fs = sorted(glob.glob(os.path.join(raw, '*JP225_USD*.csv')))
    d = pd.concat([pd.read_csv(f) for f in fs])
    d['t'] = pd.to_datetime(d.time) + pd.Timedelta(hours=9)
    return d.set_index('t').rename(columns=str.capitalize)[['Open', 'High', 'Low', 'Close', 'Volume']]

def load_hist():
    fs = sorted(glob.glob(os.path.join(raw, '*JPXJPY*.csv')))
    d = pd.concat([pd.read_csv(f, sep=';', header=None, names=['ts', 'Open', 'High', 'Low', 'Close', 'Volume']) for f in fs])
    d['t'] = pd.to_datetime(d.ts, format='%Y%m%d %H%M%S') + pd.Timedelta(hours=14)
    d['Volume'] = 1.0   # 出来高なし → 本数で代用
    return d.set_index('t')[['Open', 'High', 'Low', 'Close', 'Volume']]

for name, fn in [('oanda', load_oanda), ('hist', load_hist)]:
    d = fn().sort_index(); d = d[~d.index.duplicated()]
    tm = d.index.hour * 60 + d.index.minute
    s = d[(tm >= 540) & (tm < 900)]
    s = s[s.index.dayofweek < 5]
    s = s[[not jpholiday.is_holiday(x) for x in s.index.date]]
    # 年末年始 (12/31-1/3) 除外
    md = s.index.month * 100 + s.index.day
    s = s[~((md >= 1231) | (md <= 103))]
    r5 = s.resample('5min').agg({'Open': 'first', 'High': 'max', 'Low': 'min', 'Close': 'last', 'Volume': 'sum'}).dropna()
    g = r5.groupby(r5.index.date)
    # 5分足72本中60本以上 かつ 9:00 の足がある日だけ使う
    ok = [k for k, x in g if (x.index[0].hour, x.index[0].minute) == (9, 0) and len(x) >= 60]
    r5 = r5[pd.Index(r5.index.date).isin(ok)]
    r5.to_parquet(f'{out}_{name}_5m.parquet')
    # 夜間(前日15:00〜当日9:00)の動きを特徴量に使うため、全時間の5分足も保存
    a5 = d.resample('5min').agg({'Open': 'first', 'High': 'max', 'Low': 'min', 'Close': 'last', 'Volume': 'sum'}).dropna()
    a5.to_parquet(f'{out}_{name}_all5m.parquet')
    print(name, len(ok), 'days', r5.index.min(), r5.index.max())
