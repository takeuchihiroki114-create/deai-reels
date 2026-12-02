"""1分足 -> レギュラー時間(9:30-16:00 ET)の1分/5分足に整形して保存"""
import sys, pandas as pd
src, out = sys.argv[1], sys.argv[2]
d = pd.read_parquet(src)
d['t'] = pd.to_datetime(d.Timestamp)
d = d.set_index('t')[['Open','High','Low','Close','Volume']].sort_index()
tm = d.index.hour*60 + d.index.minute
rth = d[(tm >= 570) & (tm < 960)]
# 寝坊データ除外: 寄り付き9:30のバーが無い日 / バー数が極端に少ない日
g = rth.groupby(rth.index.date)
ok = [k for k, x in g if (x.index[0].hour, x.index[0].minute) == (9, 30) and len(x) >= 180]
rth = rth[pd.Index(rth.index.date).isin(ok)]
rth.to_parquet(out + '_1m.parquet')
r5 = rth.resample('5min', label='left', closed='left').agg(
    {'Open':'first','High':'max','Low':'min','Close':'last','Volume':'sum'}).dropna()
r5.to_parquet(out + '_5m.parquet')
print(len(ok), 'days', len(rth), '1m bars', len(r5), '5m bars')
