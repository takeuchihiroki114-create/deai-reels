"""FX3 common: cached arrays per pair, both-side runs, configuration log with day-flip null."""
import warnings;warnings.filterwarnings("ignore")
import sys,os,pickle,numpy as np,pandas as pd
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/src')
import fxlib as F
from fxlib import PAIRS,pip,_run,SLIP
NS=60_000_000_000;K=200
HERE=os.path.dirname(os.path.abspath(__file__))
SPLIT=pd.Timestamp('2016-01-01').value//(NS*1440)
class P:
    def __init__(s,p,frame=None):
        d=F.load(p) if frame is None else frame;s.p=p;s.pip=pip(p);v=lambda c:d[c].values.astype(np.float64)
        s.o,s.h,s.l,s.c=v('open'),v('high'),v('low'),v('close');s.ao,s.ah,s.al=v('a_open'),v('a_high'),v('a_low')
        s.ny=d.ny.values.astype(np.int64);s.ts=d.index.as_unit('ns').asi8;s.day=d.day.values.astype('datetime64[D]').astype(np.int64)
        s.first=np.flatnonzero(np.r_[True,s.day[1:]!=s.day[:-1]]);last=np.r_[s.first[1:],len(s.o)]
        D=pd.DataFrame(dict(day=s.day[s.first],i0=s.first,i1=last,o=s.o[s.first],h=np.maximum.reduceat(s.h,s.first),l=np.minimum.reduceat(s.l,s.first),c=s.c[last-1]))
        D=D[(D.i1-D.i0>300)].reset_index(drop=True);pc=D.c.shift(1);tr=np.maximum(D.h,pc)-np.minimum(D.l,pc)
        D['tr']=tr;D['atr']=tr.rolling(20).mean().shift(1)          # prior days only
        D['pret']=(D.c-pc).shift(1);D['pc']=pc;D['ptr']=tr.shift(1);D['pdir']=(D.c-D.o).shift(1);D['ph']=D.h.shift(1);D['pl']=D.l.shift(1)
        s.D=D.set_index('day');a=s.D.atr.reindex(np.arange(s.day[0],s.day[-1]+1)).values;s.atrd=a;s.d0=s.day[0]
    def atr(s,e):return s.atrd[s.day[e]-s.d0]
    def pos(s,ts,tol=5):
        """first bar with start>=ts (fill at its open), -1 if more than tol minutes away"""
        ts=np.asarray(ts,np.int64);j=np.searchsorted(s.ts,ts);k=j.clip(0,len(s.ts)-1);return np.where((j<len(s.ts))&(s.ts[k]-ts<=tol*NS),k,-1)
    def both(s,e,dist,hold=10**9,flat=1010,slip=SLIP):
        e=np.asarray(e,np.int64);n=len(e);d=np.broadcast_to(np.asarray(dist,float),(n,)).copy();h=np.broadcast_to(np.asarray(hold,np.int64),(n,)).copy();sl=slip*s.pip
        out=[]
        for sd in(1,-1):out.append(_run(s.o,s.h,s.l,s.ao,s.ah,s.al,s.ny,s.day,e,np.full(n,sd,np.int64),d,h,flat,sl))
        return out
DIST=dict(A25=.25,A50=.5,A100=1.,P10=10,P20=20,P40=40)
def dist(P_,e,k):return P_.atr(e)*DIST[k] if k[0]=='A' else np.full(len(e),DIST[k]*P_.pip)
def local(days,hm,z):
    """days = tz-naive dates; local clock -> utc ns"""
    m=int(hm[:2])*60+int(hm[3:]);t=pd.DatetimeIndex(days)+pd.Timedelta(minutes=m)
    return t.tz_localize(z,ambiguous=np.zeros(len(t),bool),nonexistent='shift_forward').tz_convert('UTC').as_unit('ns').asi8
TK,LN,NYZ,FR='Asia/Tokyo','Europe/London','America/New_York','Europe/Berlin'
rng=np.random.default_rng(3);FLIP=rng.integers(0,2,(30000,K)).astype(np.float32)
def tstat(y,ax=0):return y.mean(ax)/y.std(ax,ddof=1)*np.sqrt(y.shape[ax])
def ct(S,c):
    """cluster(day)-robust t of the TRADE mean; the equal-day-weight t of fxlib.stats is biased when the number of signals per day depends on the path"""
    m=S.sum(0)/c.sum();return S.sum(0)/np.sqrt(((S-m*c)**2).sum(0)+1e-12)
class Log:
    def __init__(s,name):s.name=name;s.rows=[];s.null=[]
    def add(s,cfg,day,R,Ro,why=None,null=True,**kw):
        """day int; R net in chosen direction, Ro net of the mirrored side at the same bar"""
        ok=np.isfinite(R)&np.isfinite(Ro);day,R,Ro=day[ok],R[ok],Ro[ok];why=None if why is None else why[ok]
        r=dict(cfg=cfg,**kw)
        for nm,m in(('d',day<SPLIT),('v',day>=SPLIT)):
            n=int(m.sum());r[nm+'n']=n
            if n<30:r.update({nm+'days':0,nm+'win':np.nan,nm+'R':np.nan,nm+'t':np.nan,nm+'yp':0});continue
            dd=day[m];u,i=np.unique(dd,return_inverse=True);c=np.bincount(i);y=np.bincount(i,R[m])/c
            yr=(dd.astype('datetime64[D]').astype('datetime64[Y]').astype(int));ym=pd.Series(R[m]).groupby(yr).mean()
            r.update({nm+'days':len(u),nm+'win':(R[m]>0).mean()*100,nm+'R':R[m].mean(),nm+'t':ct(np.bincount(i,R[m]),c),nm+'tl':tstat(y) if y.std()>0 else 0,nm+'yp':(ym>0).mean()})
            if why is not None:r[nm+'to']=(why[m]==0).mean()*100
            if nm=='d' and null and n>=200 and len(u)>=100:
                y=y*c;yo=np.bincount(i,Ro[m]);wa=np.bincount(i,R[m]>0);wo=np.bincount(i,Ro[m]>0);f=FLIP[u]
                Y=y[:,None]+(yo-y)[:,None]*f;Wn=(wa[:,None]+(wo-wa)[:,None]*f).sum(0)/n*100
                s.null.append(np.stack([Wn,Y.sum(0)/n,ct(Y,c[:,None])]).astype(np.float32))
        s.rows.append(r)
    def two(s,cfg,day,rl,rs,side,**kw):
        """side array of +-1 (0=no trade); rl, rs = (R,W,X)"""
        k=side!=0;L=side>0;s.add(cfg,day[k],np.where(L,rl[0],rs[0])[k],np.where(L,rs[0],rl[0])[k],np.where(L,rl[1],rs[1])[k],**kw)
    def done(s,top=15):
        T=pd.DataFrame(s.rows);T.to_parquet(f'{HERE}/{s.name}.parquet');N=np.array(s.null) if s.null else np.zeros((0,3,K));np.save(f'{HERE}/{s.name}_null.npy',N)
        s.T=T;print(f'== {s.name}: {len(T)} configs, {len(N)} eligible (n>=200,days>=100 design)')
        if len(N):
            q=lambda a:np.round(np.quantile(a,[.5,.95]),2);print('null best-of-N  win max med/95%:',q(N[:,0].max(0)),' t max:',q(N[:,2].max(0)))
        E=T[(T.dn>=200)&(T.ddays>=100)]
        show(E.sort_values('dwin',ascending=False).head(top),'by design win');show(E.sort_values('dt',ascending=False).head(top),'by design t')
        B=E[(E.dR>0)&(E.vR>0)&(E.dt>3)&(E.vt>3)];show(B.sort_values('dt',ascending=False).head(40),f'BOTH halves t>3: {len(B)}')
        G=E[(E.dt>3)];print('design t>3:',len(G),' of which validate R>0:',int((G.vR>0).sum()),' corr dR/vR',round(E.dR.corr(E.vR),2))
def show(T,h):
    print('--',h)
    for r in T.itertuples():print(f'{r.cfg:58s} D n{r.dn:6d} win{r.dwin:5.1f} R{r.dR:+.3f} t{r.dt:+.2f} y{r.dyp:.1f} | V n{r.vn:6d} win{r.vwin:5.1f} R{r.vR:+.3f} t{r.vt:+.2f} y{r.vyp:.1f}')
# ---------- calendars
def _eq(y,sp):return int((20.8431 if sp else 23.2488)+.242194*(y-1980)-int((y-1980)/4))
def jp_holidays():
    H=set();T=pd.Timestamp
    nth=lambda y,m,k:[x for x in pd.date_range(f'{y}-{m}-01',periods=31) if x.month==m and x.weekday()==0][k-1]
    for y in range(2006,2028):
        h=[T(y,1,1),nth(y,1,2),T(y,2,11),T(y,3,_eq(y,1)),T(y,4,29),T(y,5,3),T(y,5,4),T(y,5,5),nth(y,9,3),T(y,9,_eq(y,0)),T(y,11,3),T(y,11,23)]
        if y<=2018:h.append(T(y,12,23))
        if y>=2020:h.append(T(y,2,23))
        if y==2020:h+=[T(y,7,23),T(y,7,24),T(y,8,10)]
        elif y==2021:h+=[T(y,7,22),T(y,7,23),T(y,8,8)]
        else:
            h+=[nth(y,7,3),nth(y,10,2)]
            if y>=2016:h.append(T(y,8,11))
        if y==2019:h+=[T(y,4,30),T(y,5,1),T(y,5,2),T(y,10,22)]
        S=set(h)
        for x in sorted(h):
            if x.weekday()==6:
                z=x+pd.Timedelta('1D')
                while z in S:z+=pd.Timedelta('1D')
                S.add(z)
        for x in list(S):
            if x+pd.Timedelta('2D') in S and x+pd.Timedelta('1D') not in S and (x+pd.Timedelta('1D')).weekday()<5 and x.month==9:S.add(x+pd.Timedelta('1D'))
        H|=S|{T(y,1,2),T(y,1,3),T(y,12,31)}
    return H
JH=jp_holidays()
def jp_bdays(a='2007-01-01',b='2027-12-31'):
    d=pd.bdate_range(a,b);return d[~d.isin(list(JH))]
def gotobi(b=None):
    b=jp_bdays() if b is None else b;bs=set(b);G=set();eom=set()
    for m in pd.period_range(b[0],b[-1],freq='M'):
        s=m.to_timestamp();last=m.days_in_month
        for x in{5,10,15,20,25,30,last}:
            if x>last:continue
            z=s+pd.Timedelta(days=x-1)
            while z not in bs and z>=b[0]:z-=pd.Timedelta('1D')
            if z in bs:
                G.add(z)
                if x==last:eom.add(z)
    return G,eom
