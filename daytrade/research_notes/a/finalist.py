"""TEAM A finalists, FROZEN: 'capitulation gap' long. trades(variant) -> gross returns. Reads only through lib (DT_DATA respected).
Pre-open: to20>=1e9, prev close>=100, >=80 bars, yesterday closed in the bottom 20% of its range (clv<0.2). variant 2 also RSI(2)<20.
Entry: buy the opening auction iff open <= pc*(1-2*ATR20%) and open > pc*0.88 (deeper = limit-down risk, skip). Limit-on-open order gives the first
condition without lookahead; the 12% floor and the 5/day cap over ALL gappers need the pre-open indicative quote.
Max 5/day, ranked by yesterday's open->close fall / ATR (most negative first).
Exit: resting sell limit at entry*(1+k*ATR%), k=0.8 (v1) / 0.6 (v2), credited only if high trades THROUGH it; otherwise official close. No stop."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','src'))
import lib,numpy as np,pandas as pd
CLV,GATR,FLOOR,CAP=.2,2.0,.12,5; K={1:.8,2:.6}; RSI={1:None,2:20.}
def trades(variant=1):
    d=lib.daily(); sid=pd.factorize(d.sym)[0]; g=lambda x:x.groupby(sid)
    c,pc,h,l,o=(d[k].astype(float) for k in('close','pc','high','low','open'))
    tr=(np.maximum(h,pc)-np.minimum(l,pc))/pc
    d['atr']=g(g(tr).rolling(20).mean().reset_index(level=0,drop=True).sort_index()).shift(1)
    rg=h-l; d['clv']=g((c-l)/rg.where(rg>0)).shift(1); d['oc1z']=g(c/o-1).shift(1)/d.atr
    dc=g(c).diff(); ew=lambda x:x.groupby(sid).ewm(alpha=.5,adjust=False).mean().reset_index(level=0,drop=True).sort_index()
    up,dn=ew(dc.clip(lower=0)),ew((-dc).clip(lower=0)); d['rsi2']=g(100*up/(up+dn+1e-12)).shift(1)
    okp=g(d.ok.astype(int)).shift(1).fillna(0)>0; age=g(c).cumcount()
    m=(d.to20>=1e9)&d.ok&okp&(pc>=100)&(age>=80)&(d.date>='2010-01-01')&(d.clv<CLV)&(o<=pc*(1-GATR*d.atr))&(o>pc*(1-FLOOR))
    if RSI[variant]: m&=d.rsi2<RSI[variant]
    t=d[m].sort_values(['date','oc1z','sym']).groupby('date').head(CAP).copy()
    t['side']=1; t['px']=t.open.astype(float); t['tp']=K[variant]*t.atr
    t['hit']=t.high>t.px*(1+t.tp); t['ret']=np.where(t.hit,t.tp,t.close/t.px-1)
    return t[['sym','date','side','px','ret','tp','hit','close','pc','atr','clv','rsi2','oc1z','to20']].reset_index(drop=True)
if __name__=='__main__':
    for v in(1,2):
        t=trades(v)
        for n,a,b in(('design 2010-19','2010','2020'),('valid 2020-25H1','2020','2025-07-01'),('sealed 2025-07+','2025-07-01','2099')):
            u=t[(t.date>=a)&(t.date<b)]
            for c in(.001,.002): print(v,n,c,{k:(float(x) if x is not None else None) for k,x in lib.stats(u,c).items()})
        y=t.groupby(t.date.dt.year).ret.agg(n='size',win=lambda x:round((x>.001).mean()*100),bp=lambda x:round(x.mean()*1e4-10)); print(y.T.to_string())
