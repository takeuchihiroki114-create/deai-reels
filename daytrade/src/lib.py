"""Shared engine. DATA dir from env DT_DATA (default research = up to 2025-06-30)."""
import os,numpy as np,pandas as pd
from numba import njit
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); DATA=os.path.join(ROOT,os.environ.get('DT_DATA','research'))
COST=0.0010   # round trip (spread+slippage), fraction. Also report 0.0020.
def daily():
    """sym,date,open..volume, pc=prev close, to20=PAST 20d median turnover(yen), ok=valid bar. Sorted sym,date.
    All features other than open/pc/to20 of the trade day MUST be shifted by 1 within sym."""
    d=pd.read_parquet(DATA+'/daily.parquet').reset_index(drop=True); d['sym']=d.sym.astype(str)
    return d
def hourly():
    h=pd.read_parquet(DATA+'/h1.parquet').reset_index(drop=True); h['sym']=h.sym.astype(str); return h.sort_values(['sym','dt'])
def index_prev(sym,dates):
    """close & 1d return of an index from the last session with date STRICTLY BEFORE each JP date (known pre-open)."""
    i=pd.read_parquet(DATA+'/idx.parquet'); i=i[i.sym==sym].sort_values('date'); i=i.assign(ret=i.close.pct_change())[['date','close','ret']]
    q=pd.DataFrame({'d':pd.DatetimeIndex(sorted(set(dates)))}); i['date']=i.date.astype(q.d.dtype)
    return pd.merge_asof(q,i,left_on='d',right_on='date',allow_exact_matches=False).set_index('d')[['close','ret']]
@njit
def _sim(o,h,l,s0,s1,k,px,side,tp,sl,dopen_bar,last,xk):
    n=len(px); ex=np.empty(n); why=np.zeros(n,np.int8); xb=np.zeros(n,np.int64)
    for i in range(n):
        T=px[i]*(1+side[i]*tp[i]); S=px[i]*(1-side[i]*sl[i]); ex[i]=last[i]; xb[i]=99
        for b in range(s0[i]+k[i],s1[i]):
            j=b-s0[i]
            if j>=xk[i]: ex[i]=o[b]; why[i]=3; xb[i]=j; break     # time exit at bar open
            first=(j==k[i]) and not dopen_bar[i]                    # filled inside this bar: TP not credited
            if j>k[i]:                                             # gap through at bar open
                if side[i]*(o[b]-S)<=0: ex[i]=o[b]; why[i]=2; xb[i]=j; break
            adv=l[b] if side[i]>0 else h[b]; fav=h[b] if side[i]>0 else l[b]
            if side[i]*(adv-S)<=0: ex[i]=S; why[i]=2; xb[i]=j; break   # stop first, pessimistic
            if (not first) and side[i]*(fav-T)>0: ex[i]=T; why[i]=1; xb[i]=j; break  # must trade THROUGH the limit
    return ex,why,xb
def sim(tr,h,tp,sl,exit_bar=99):
    """tr columns: sym,date,side(+1/-1),px(entry),k(entry bar no. of that day, 0=09:00..),at_open(bool: filled exactly at bar open),dclose(official daily close).
    tp/sl fractions (scalar or array; use 9 for none). exit_bar: exit at open of that bar number, 99 = official close."""
    h=h.reset_index(drop=True); g=h.groupby(['sym','date'],sort=False).size().rename('n').reset_index(); g['s0']=g.n.cumsum()-g.n
    t=tr.merge(g,on=['sym','date'],how='inner').reset_index(drop=True); n=len(t); A=lambda x:np.broadcast_to(np.asarray(x,float),(n,)).copy()
    if not np.isscalar(tp) or not np.isscalar(sl): assert n==len(tr),'rows lost: pass tp/sl as columns and prefilter'
    e,w,x=_sim(h.open.values.astype(float),h.high.values.astype(float),h.low.values.astype(float),t.s0.values,(t.s0+t.n).values,t.k.values.astype(np.int64),t.px.values.astype(float),t.side.values.astype(float),A(tp),A(sl),t.at_open.values.astype(bool),t.dclose.values.astype(float),A(exit_bar))
    t['exit']=e; t['why']=w; t['xbar']=x; t['ret']=t.side*(t.exit/t.px-1); return t
def stats(t,cost=COST,ret='ret'):
    """win = NET profit >0. t_day = t-stat of daily mean net return (clusters same-day trades). be_win = breakeven win rate given avg win/loss."""
    if len(t)==0: return dict(n=0)
    r=t[ret].values-cost; day=pd.Series(r).groupby(t.date.values).mean(); w=r[r>0]; L=-r[r<=0]
    aw,al=(w.mean() if len(w) else 0),(L.mean() if len(L) else 0)
    m=pd.Series(r).groupby(pd.DatetimeIndex(t.date.values).to_period('M')).mean()
    return dict(n=len(r),days=len(day),win=round((r>0).mean()*100,1),be_win=round(100*al/(aw+al),1) if aw+al else None,avg_bp=round(r.mean()*1e4,1),day_bp=round(day.mean()*1e4,1),pf=round(w.sum()/L.sum(),2) if L.sum()>0 else None,t_day=round(day.mean()/day.std()*len(day)**.5,2) if len(day)>2 else None,pos_months=round((m>0).mean()*100),worst_day=round(day.min()*100,1))
