"""C1 五十日の詳細: 勝率 / 年別 / 曜日 / 2023年以降の様子（参考: OOS を見た後なので証拠にはしない）"""
import sys, numpy as np, pandas as pd, jpholiday
from fxlib import load, Px, trades, local_days, at_local, COST
from fround1_utils import is_gotobi
x = Px(load(sys.argv[1] + '/usdjpy.parquet'))
days = local_days(x, 'Asia/Tokyo', '2010-01-01', '2026-12-31'); days = days[[not jpholiday.is_holiday(d) for d in days]]
g = is_gotobi(days); dd = days[g]
t = trades(x, at_local(dd, (7, 0), 'Asia/Tokyo'), at_local(dd, (9, 55), 'Asia/Tokyo'), np.ones(len(dd)), COST['usdjpy'])
t['y'] = t.date.dt.year
print('勝率(コスト後>0) IS', round((t[t.date < '2019'].bp > 0).mean() * 100, 1), '% / OOS', round((t[t.date >= '2019'].bp > 0).mean() * 100, 1), '%')
print('年別: 回数 / 平均bp / 勝率%'); print(t.groupby('y').bp.agg(['count', 'mean', lambda s: (s > 0).mean() * 100]).round(1).to_string())
print('\n(参考) 期間別・時間帯別の平均bp  ※2023年以降は OOS を見た後の後追い分析')
for a, b in [('2010', '2019'), ('2019', '2023'), ('2023', '2027')]:
    r = []
    for h0, h1 in [((0, 0), (9, 55)), ((6, 0), (9, 55)), ((7, 0), (9, 55)), ((8, 0), (9, 55)), ((9, 0), (9, 55)), ((7, 0), (9, 30))]:
        m = (dd >= a) & (dd < b)
        tt = trades(x, at_local(dd[m], h0, 'Asia/Tokyo'), at_local(dd[m], h1, 'Asia/Tokyo'), np.ones(m.sum()), COST['usdjpy'])
        r.append(f'{h0[0]}:{h0[1]:02d}→{h1[0]}:{h1[1]:02d} {tt.bp.mean():+5.2f}(t{tt.bp.mean()/tt.bp.std()*np.sqrt(len(tt)):+.1f})')
    print(f'  {a}-{int(b)-1}: ' + '  '.join(r))
