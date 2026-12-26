"""EXPLORATORY (post hoc), frozen before the seal is opened: work_f2 rule with turnover floor 5bn (v1) or 10bn yen (v2).
S&P500 last session < -2%; liquid names gapping -5%..-15%; buy the 5 deepest at the opening auction; TP=SL=1 ATR20% (prior day); else close. Stop first on daily bars.
exit columns: ret=stop-first, ret_opt=target-first."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','src'))
import lib,numpy as np,pandas as pd
def trades(variant=1):
    MIN={1:5e9,2:1e10}[variant]
    d=lib.daily();g=lambda x:x.groupby(d.sym,sort=False)
    tr=((np.maximum(d.high,d.pc)-np.minimum(d.low,d.pc))/d.pc).astype(float)
    a=g(tr).rolling(20).mean().reset_index(level=0,drop=True).reindex(d.index);d['atr']=g(a).shift(1);d['gap']=d.open/d.pc-1
    d=d[(d.to20>=MIN)&d.ok&(d.pc>=100)&d.atr.notna()];s=lib.index_prev('^GSPC',d.date.unique()).ret
    z=d[(d.date.map(s)<-.02)&(d.gap<=-.05)&(d.gap>-.15)].sort_values(['date','gap']).groupby('date').head(5).copy()
    z['side']=1;z['px']=z.open.astype(float);c=z.close/z.px-1;up=z.high/z.px-1>z.atr;dn=1-z.low/z.px>=z.atr
    z['ret']=np.where(dn,-z.atr,np.where(up,z.atr,c));z['ret_opt']=np.where(up,z.atr,np.where(dn,-z.atr,c))
    return z[['sym','date','side','px','ret','atr','gap']].reset_index(drop=True)
if __name__=='__main__':
    for v in(1,2):
        t=trades(v)
        for a,b in(('2010','2020'),('2020','2099')):print(v,a,{k:float(x) for k,x in lib.stats(t[(t.date>=a)&(t.date<b)]).items()})
