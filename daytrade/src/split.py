import pandas as pd,numpy as np
CUT='2025-07-01'
d=pd.read_parquet('data/all_d.parquet').sort_values(['sym','dt']); d['date']=d.dt.dt.normalize(); d=d.drop(columns='dt')
g=d.groupby('sym',observed=True)
d['pc']=g.close.shift(1); d['to20']=(d.close*d.volume).groupby(d.sym,observed=True).transform(lambda x:x.rolling(20).median().shift(1))
ok=(d.high>=d[['open','close']].max(axis=1)*.9999)&(d.low<=d[['open','close']].min(axis=1)*1.0001)&(d.low>0)&((d.open/d.pc-1).abs()<.35)&((d.close/d.open-1).abs()<.5)
print('bad daily among volume>0',(~ok&(d.volume>0)&d.pc.notna()).mean()); d['ok']=ok&(d.volume>0)
# keep any symbol that was ever liquid, whole history for indicators
s=d.groupby('sym',observed=True).to20.max(); d=d[d.sym.isin(s[s>=5e8].index)]; d['sym']=d.sym.astype(str).astype('category')
h=pd.read_parquet('data/liq_1h.parquet').sort_values(['sym','dt']); h['date']=h.dt.dt.normalize(); h['hm']=h.dt.dt.hour*100+h.dt.dt.minute
print(h.groupby('hm').agg(n=('open','size'),v0=('volume',lambda x:(x.fillna(0)==0).mean())))
a=h.groupby(['sym','date'],observed=True).agg(o=('open','first'),hi=('high','max'),lo=('low','min'),c=('close','last'),n=('hm','size')).reset_index()
a['sym']=a.sym.astype(str); m=a.merge(d.assign(sym=d.sym.astype(str)),on=['sym','date']); 
for x,y in(('o','open'),('hi','high'),('lo','low'),('c','close')): e=(m[x]/m[y]-1); print(x,'median abs',e.abs().median(),'>0.2%:',(e.abs()>.002).mean())
i=pd.read_parquet('data/idx_d.parquet'); i['date']=i.dt.dt.normalize(); i['sym']=i.sym.astype(str)
d[d.date<CUT].to_parquet('research/daily.parquet'); h[h.date<CUT].to_parquet('research/h1.parquet'); i[i.date<CUT].to_parquet('research/idx.parquet')
d.to_parquet('SEALED/daily.parquet'); h.to_parquet('SEALED/h1.parquet'); i.to_parquet('SEALED/idx.parquet')
print(len(s[s>=5e8]),d.date.min(),h.date.min())
print(i.groupby('sym').dt.agg(['min','max']))
