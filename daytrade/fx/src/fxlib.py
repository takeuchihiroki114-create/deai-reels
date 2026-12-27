"""FX engine. 1-minute BID bars, ts = bar START, UTC, DST-verified. Default data: fx/research (2007..2023). Never open fx/SEALED or fx/raw."""
import os,json,numpy as np,pandas as pd
from numba import njit
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));PAIRS='usdjpy eurusd gbpusd eurjpy gbpjpy audjpy audusd chfjpy nzdusd'.split()
SPR=json.load(open(ROOT+'/src/spread_pips_by_ny_hour.json'));SLIP=0.2   # pips, charged once per trade on top of the measured spread
pip=lambda p:.01 if 'jpy' in p else .0001
def load(p,start='2007',end='2024'):
    """index ts(UTC); open,high,low,close = bid; a_open..a_close = ask; ny = New York clock minute 0..1439; day = FX trade date (rolls 17:00 NY, tz-naive)."""
    if os.environ.get('FX_DATA')=='SEALED':
        import glob
        d=pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(f'{ROOT}/SEALED/tick1m/{p[:3]}_{p[3:]}_*.parquet'))]);d.index=d.index.tz_localize('UTC') if d.index.tz is None else d.index
    else:
        d=pd.read_parquet(f'{ROOT}/research/{p}.parquet')
    d=d[~d.index.duplicated()].sort_index();d=d[d.index>=pd.Timestamp(start,tz='UTC')];d=d[d.index<pd.Timestamp(end,tz='UTC')] if os.environ.get('FX_DATA')!='SEALED' else d
    l=d.index.tz_convert('America/New_York');d['ny']=(l.hour*60+l.minute).astype('int32');d['day']=(l.tz_localize(None)+pd.Timedelta('7h')).normalize()
    if 'a_open' not in d:
        s=np.array(SPR[p])[l.hour]*pip(p)
        for c in('open','high','low','close'):d['a_'+c]=d[c]+s
    return d
@njit
def _run(bo,bh,bl,ao,ah,al,ny,day,ent,side,D,hold,flat,slip):
    n=len(ent);R=np.empty(n);W=np.zeros(n,np.int8);X=np.empty(n,np.int64);N=len(bo)
    for i in range(n):
        e=ent[i];d=D[i];L=side[i]>0;px=ao[e] if L else bo[e];r=np.nan;j=e
        while True:
            if j>=N or day[j]!=day[e] or ny[j]>=flat and ny[j]<1020 or j-e>=hold[i]:      # time exit at this bar's open
                k=min(j,N-1);r=((bo[k]-px) if L else (px-ao[k]))/d;W[i]=0;break
            lo,hi=(bl[j],bh[j]) if L else (al[j],ah[j]);o=bo[j] if L else ao[j]
            if L:
                if lo<=px-d:r=(min(o,px-d) if j>e else px-d)-px;r/=d;W[i]=2;break                # stop first; gap fills at open
                if hi>=px+d:r=1.;W[i]=1;break
            else:
                if hi>=px+d:r=px-(max(o,px+d) if j>e else px+d);r/=d;W[i]=2;break
                if lo<=px-d:r=1.;W[i]=1;break
            j+=1
        R[i]=r-slip/d;X[i]=min(j,N-1)
    return R,W,X
def run(d,p,ent,side,dist,hold=10**9,flat=1010):
    """RR 1:1. ent = POSITIONS (iloc) of the bar whose OPEN is the fill (signal bar + 1!). dist = TP=SL distance in PRICE units (scalar/array).
    Flat by `flat` minutes NY clock (1010=16:50) => same-day exit. Returns DataFrame(ts,day,side,R,why 1=TP 2=SL 0=time,exit_i). R is NET of spread & slippage in risk units."""
    ent=np.asarray(ent,np.int64);n=len(ent);f=lambda x,t:np.broadcast_to(np.asarray(x,t),(n,)).copy();v=lambda c:d[c].values.astype(np.float64)
    g=pd.factorize(d.day)[0].astype(np.int64)
    R,W,X=_run(v('open'),v('high'),v('low'),v('a_open'),v('a_high'),v('a_low'),d.ny.values.astype(np.int64),g,ent,f(side,np.int64),f(dist,float),f(hold,np.int64),flat,SLIP*pip(p))
    return pd.DataFrame(dict(ts=d.index[ent],day=d.day.values[ent],side=f(side,np.int64),R=R,why=W,exit_i=X,pair=p))
def nonoverlap(t):
    k=[];last=-1
    for i,(e,x) in enumerate(zip(t.e.values,t.exit_i.values)):
        if e>last:k.append(i);last=x
    return t.iloc[k]
def stats(t):
    """win=% with R>0; tpshare=TP/(TP+SL); avgR; t_day clusters by day (all pairs pooled); breakeven at 1:1 ~50% since cost is already in R."""
    if len(t)==0:return dict(n=0)
    y=t.groupby('day').R.mean();r=t.why.values;yr=t.groupby(pd.DatetimeIndex(t.day).year).R.mean()
    return dict(n=len(t),days=len(y),win=round((t.R>0).mean()*100,1),tpshare=round((r==1).sum()/max((r>0).sum(),1)*100,1),timeout=round((r==0).mean()*100),avgR=round(t.R.mean(),3),t_day=round(y.mean()/y.std()*len(y)**.5,2) if len(y)>2 else None,yrs_pos=f'{(yr>0).sum()}/{len(yr)}')
