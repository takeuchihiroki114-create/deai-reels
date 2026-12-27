"""Team FX3 finalists, parameters frozen on 2007-2015.
 'fix'   USDJPY SHORT at the open of the 09:55 Tokyo bar (nakane fixing) on gotobi days or Fridays that are Japanese bank business days;
         TP=SL=20 pips, out at 12:00 Tokyo at the latest.
 'open'  EURJPY at the open of the 09:00 Tokyo bar: FADE the 07:00->09:00 Tokyo move when larger than 0.2 x ATR20 (prior FX days);
         TP=SL=20 pips, out after 120 bars at the latest.
gotobi = 5,10,15,20,25,30 and month-end, moved back to the previous Japanese bank business day."""
import os,sys,numpy as np,pandas as pd
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[os.path.dirname(H)+'/src',H]
import fxlib as F
from c3 import JH,gotobi          # only calendar helpers (no price data, no fitted values)
VARIANTS=('fix','open')
def _pos(ix,days,hm,tol=5):
    t=(pd.DatetimeIndex(days)+pd.Timedelta(hm+':00')).tz_localize('Asia/Tokyo').tz_convert('UTC').as_unit('ns').asi8;j=np.searchsorted(ix,t);k=j.clip(0,len(ix)-1)
    return np.where((j<len(ix))&(ix[k]-t<=tol*60*10**9),k,-1)
def trades(variant='fix',data=None):
    p={'fix':'usdjpy','open':'eurjpy'}[variant];d=F.load(p) if data is None else data;ix=d.index.as_unit('ns').asi8;tk=d.index[[0,-1]].tz_convert('Asia/Tokyo').tz_localize(None).normalize()
    b=pd.bdate_range(tk[0],tk[1])
    if variant=='fix':
        full=pd.bdate_range('2006-12-01','2027-12-31');full=full[~full.isin(list(JH))];G=gotobi(full)[0]
        b=b[~b.isin(list(JH))];b=b[b.isin(list(G))|(b.weekday==4)];e,x=_pos(ix,b,'09:55'),_pos(ix,b,'12:00');k=(e>0)&(x>e);e,x=e[k],x[k]
        return F.run(d,p,e,-1,20*F.pip(p),hold=x-e)
    g=d.groupby('day').agg(h=('high','max'),l=('low','min'),c=('close','last'),n=('close','size'));g=g[g.n>300];pc=g.c.shift(1)
    atr=(np.maximum(g.h,pc)-np.minimum(g.l,pc)).rolling(20).mean().shift(1)
    e,s=_pos(ix,b,'09:00'),_pos(ix,b,'07:00');k=(e>0)&(s>=0);e,s=e[k],s[k];dy=d.day.values;k=dy[e]==dy[s];e,s=e[k],s[k]
    m=(d.close.values[e-1]-d.open.values[s])/atr.reindex(dy[e]).values;k=np.nan_to_num(np.abs(m))>.2
    return F.run(d,p,e[k],-np.sign(m[k]).astype(int),20*F.pip(p),hold=120)
if __name__=='__main__':
    for v in VARIANTS:
        for sl in(.2,1.):
            F.SLIP=sl;t=trades(v);h=t.ts<pd.Timestamp('2016',tz='UTC')
            print(v,'SLIP',sl,'ALL',F.stats(t))
            if os.environ.get('FX_DATA')!='SEALED':print('   D',F.stats(t[h]),'\n   V',F.stats(t[~h]));print('   by year',t.groupby(t.ts.dt.year).R.agg(['size','mean']).round(2).T.to_string()) if sl==.2 else None
