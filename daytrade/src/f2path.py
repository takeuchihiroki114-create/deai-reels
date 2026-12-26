# 1 ATR 1:1 rule, order of touch resolved on hourly bars
import sys,importlib.util as iu;sys.path.insert(0,'src');from lib import *
d=daily()[['sym','date','close']].rename(columns={'close':'dclose'});h=hourly()
for w,v in(('f2',1),('g2',1),('g2',2)):
    sp=iu.spec_from_file_location(w,f'work_{w}/finalist.py');m=iu.module_from_spec(sp);sp.loader.exec_module(m);t=m.trades(v);t=t[t.date>='2025-07-01'].drop(columns='ret').merge(d,on=['sym','date']).assign(k=0,at_open=True)
    n0=len(t);t=t.merge(h[['sym','date']].drop_duplicates(),on=['sym','date'])
    s=sim(t,h,t.atr.values,t.atr.values)
    for c in(.001,.002):print(w,v,'hourly path',c,'of',n0,{k:round(float(x),2) for k,x in stats(s,c).items() if x is not None})
