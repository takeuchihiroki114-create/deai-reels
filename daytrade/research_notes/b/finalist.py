"""FROZEN. Panic-rebound spike short (daily-exact; resting sell limit, exit official close).
Market day before was bad (equal-weight universe close/close return m1 < M1), stock fell on that day (r1 < R1).
Place a sell-short limit at open*(1+X*ATR20/price). Filled only if traded THROUGH. Cover at official close.
variant=1: X=2.0, M1=-1.5%, R1=-3%   variant=2: X=1.5, M1=-1.0%, R1=-3% (more trades, lower win).
ret is GROSS. trades(cap5=True) = average-luck cap: every fill kept but column w = min(n,5)/n for weighting."""
import os,sys
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,os.path.join(ROOT,'src'))
import numpy as np,pandas as pd,lib
P={1:(2.0,-.015,-.03),2:(1.5,-.010,-.03)}
def signals():
    d=lib.daily(); k=d.sym; pc=d.pc.astype(float); c=d.close.astype(float)
    tr=((np.maximum(d.high,d.pc)-np.minimum(d.low,d.pc))/d.pc).astype(float)
    a=tr.groupby(k,sort=False).rolling(20).mean().reset_index(level=0,drop=True).reindex(d.index)
    d['atr']=a.groupby(k,sort=False).shift(1); d['r1']=(c/pc-1).groupby(k,sort=False).shift(1)
    u=d[(d.to20>=1e9)&d.ok&(d.pc>=100)&d.atr.notna()&d.r1.notna()].copy()
    u['m1']=u.groupby('date').r1.transform('mean'); return u      # known at previous close
def trades(variant=1,u=None):
    x,M,R=P[variant]; u=signals() if u is None else u; L=u.open*(1+x*u.atr)
    m=(u.high>L)&(u.m1<M)&(u.r1<R)&((L/u.pc-1).abs()<.13)         # .13: stay clear of the daily price limit
    t=u[m].copy(); t['px']=L[m]; t['side']=-1; t['ret']=-(t.close/t.px-1)
    n=t.groupby('date').sym.transform('size'); t['n_day']=n; t['w']=np.minimum(n,5)/n
    return t[['sym','date','side','px','ret','close','atr','r1','m1','n_day','w']].reset_index(drop=True)
if __name__=='__main__':
    u=signals()
    for v in(1,2):
        t=trades(v,u)
        for a,b in((2010,2019),(2020,2025)):
            q=t[t.date.dt.year.between(a,b)]
            for c in(.001,.002):
                r=q.ret-c;print(v,a,b,c,lib.stats(q,c),'| cap5 win %.1f avg %.1fbp'%(((r>0)*q.w).sum()/q.w.sum()*100,(r*q.w).sum()/q.w.sum()*1e4))
