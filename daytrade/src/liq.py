import pandas as pd,numpy as np
d=pd.read_parquet('data/all_d.parquet').sort_values(['sym','dt'])
print('dups',d.duplicated(['sym','dt']).sum(), 'zero vol',(d.volume.fillna(0)==0).mean())
d['to']=d.close*d.volume
d['to20']=d.groupby('sym',observed=True)['to'].transform(lambda x:x.rolling(20).median().shift(1))
r=d[(d.dt>='2024-01-01')]
g=r.groupby('sym',observed=True).to20.agg(lambda x:(x>=1e9).mean()); s=g[g>.1].index.tolist()
open('data/liq.txt','w').write('\n'.join(s)); print(len(s))
l=d[d.to20>=1e9]; print(l.groupby(l.dt.dt.year).size()/l.groupby(l.dt.dt.year).dt.nunique())
