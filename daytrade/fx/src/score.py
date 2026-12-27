import sys,os,importlib.util as iu;os.environ['FX_DATA']='SEALED'
R='.';sys.path[:0]=[R+'/src',R+'/work_fx3'];import fxlib as F,numpy as np,pandas as pd
def L(t):s=iu.spec_from_file_location('f'+t,f'{R}/work_{t}/finalist.py');m=iu.module_from_spec(s);s.loader.exec_module(m);return m
def tw(t):s=t.groupby('day').R.agg(['sum','size']);r=t.R.mean();return round(s['sum'].sum()/np.sqrt(((s['sum']-r*s['size'])**2).sum()),2)
m3,m1=L('fx3'),L('fx1');keep=[]
for nm,f in(('fix 仲値',lambda:m3.trades('fix')),('open 9時',lambda:m3.trades('open')),('RSI A',lambda:m1.trades('A')),('RSI B',lambda:m1.trades('B'))):
    for sl in(.2,1.):
        F.SLIP=sl;t=f();t=t[t.ts>=pd.Timestamp('2024',tz='UTC')];s=F.stats(t);n=len(t);w=(t.R>0).mean();print(nm,'slip',sl,{k:(float(v) if hasattr(v,'item') else v) for k,v in s.items()},'t_tw',tw(t),'winCI %.0f-%.0f'%tuple(100*(w+z*1.96*(w*(1-w)/n)**.5) for z in(-1,1)))
        if sl==.2:print('   year',t.groupby(t.ts.dt.year).R.agg(['size','mean']).round(3).to_dict('index'));keep.append(t.assign(rule=nm))
        if sl==.2 and len(t.pair.unique())==1:
            d=F.load(t.pair.iloc[0]);x=d.loc[t.ts];print('   entry spread pips median/p90',((x.a_open-x.open)/F.pip(t.pair.iloc[0])).quantile([.5,.9]).round(2).tolist())
pd.concat(keep).to_parquet(R+'/sealed_trades.parquet')
