"""FX1 finalist (CANDIDATE, threshold picked with both halves visible - see REPORT.md).
RSI-extreme continuation: 15m bars (17:00-NY day clock), Wilder RSI14 leaves >TH (back below) -> BUY / leaves <100-TH -> SELL, i.e. trade WITH the extreme move after its first pause.
Entry = open of first 1m bar after the 15m close; entry clock 08:00-11:59 New York; daily ATR20 (completed days) / its 250-day median < 0.9; TP=SL=0.25*ATR20; flat 16:50 NY; one trade at a time per pair; 9 pairs.
variant 'A' TH=82, 'B' TH=85."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../src'))
import fxlib as F,numpy as np,pandas as pd
TH={'A':82.,'B':85.}
def daily(d):
    g=d.groupby('day');x=pd.DataFrame(dict(h=g.high.max(),l=g.low.min(),c=g.close.last(),n=g.size()));return x[x.n>300]
def trades(variant='A',pairs=F.PAIRS):
    out=[]
    for p in pairs:
        d=F.load(p);D=daily(d)
        if os.environ.get('FX_DATA')=='SEALED':   # warm up the daily ATR/median with research days that precede the sealed data
            r=pd.read_parquet(f'{F.ROOT}/research/{p}.parquet',columns=['high','low','close']);r=r[r.index>=pd.Timestamp('2022-06-01',tz='UTC')]
            r['day']=(r.index.tz_convert('America/New_York').tz_localize(None)+pd.Timedelta('7h')).normalize();q=daily(r);D=pd.concat([q[q.index<D.index[0]],D])
        a=(np.maximum(D.h,D.c.shift())-np.minimum(D.l,D.c.shift())).rolling(20).mean();v=a/a.rolling(250,min_periods=60).median()
        days=pd.DatetimeIndex(sorted(set(d.day)|set(D.index)));a,v=[x.reindex(days).ffill().shift(1) for x in(a,v)]   # completed days only
        k=d.day.values.astype('datetime64[D]').astype(np.int64)*1000+((d.ny.values+420)%1440)//15
        last=np.flatnonzero(np.r_[k[1:]!=k[:-1],False]);c=d.close.values[last];dc=np.diff(c,prepend=c[0])
        w=lambda x:pd.Series(x).ewm(alpha=1/14,adjust=False).mean().values
        u,n=w(np.maximum(dc,0)),w(np.maximum(-dc,0));rs=100*u/np.maximum(u+n,1e-12);th=TH[variant];z=np.where(rs>th,1,np.where(rs<100-th,-1,0))
        s=np.r_[0,np.where((z[1:]==0)&(z[:-1]!=0),z[:-1],0)];e=last+1;ny=d.ny.values[e];gap=(d.index[e]-d.index[last])<=pd.Timedelta('10min')
        A,V=a.reindex(d.day.values[e]).values,v.reindex(d.day.values[e]).values;m=(s!=0)&(ny>=480)&(ny<720)&gap&(V<.9)&np.isfinite(A)
        if m.any():
            t=F.run(d,p,e[m],s[m],.25*A[m]);t['e']=e[m];t['atr']=A[m];out.append(F.nonoverlap(t))
    return pd.concat(out,ignore_index=True)
if __name__=='__main__':
    def tw(t):
        s=t.groupby('day').R.agg(['sum','size']);r=t.R.mean();return round(s['sum'].sum()/np.sqrt(((s['sum']-r*s['size'])**2).sum()),2)
    for slip in(.2,1.):
        F.SLIP=slip
        for v in'AB':
            t=trades(v);h=t.day<'2016'
            for nm,g in(('design',t[h]),('validate',t[~h])):print(slip,v,nm,F.stats(g),'t_tradeweighted',tw(g))
            if slip==.2:
                print(t.groupby(['pair',h]).R.agg(['size','mean']).unstack().round(2).to_string());print(t.groupby(pd.DatetimeIndex(t.day).year).R.agg(['size','sum','mean']).round(2).T.to_string());print(t.groupby(['side',h]).R.agg(['size','mean']).unstack().round(3).to_string())
                o=t.sort_values('ts').drop_duplicates('day');print('first trade of the day only:',[(len(g),round((g.R>0).mean()*100,1),round(g.R.mean(),3),tw(g)) for g in(o[o.day<'2016'],o[o.day>='2016'])],'median SL pips',round((.25*t.atr/t.pair.map(F.pip)).median(),1))
