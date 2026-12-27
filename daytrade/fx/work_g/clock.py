"""Module 1: hold by the clock. Module 2: momentum/reversal by lookback. All net bp, clustered by date."""
import numpy as np,pandas as pd,sys,warnings;warnings.filterwarnings('ignore')
R='.';sys.path[:0]=[R+'/work_fx3',R+'/src'];from c3 import JH,gotobi
P=pd.read_parquet(R+'/work_g/PR.parquet');H=pd.read_parquet(R+'/work_g/HR.parquet');full=pd.date_range(P.index[0],P.index[-1],freq='30min');P=P.reindex(full);H=H.reindex(full);L=np.log(P)*1e4
G=set(gotobi(pd.DatetimeIndex([x for x in pd.bdate_range('2006-12-01','2027-12-31') if x not in JH]))[0]);rows=[]
def st(x,yr):
    o=[]
    for m in(yr<2016,yr>=2016):
        y=x[m];y=y[np.isfinite(y)];o+=[len(y),y.mean() if len(y) else np.nan,y.mean()/y.std()*len(y)**.5 if len(y)>30 else np.nan]
    return o
for z in('Asia/Tokyo','Europe/London','America/New_York'):
    l=full.tz_convert(z);hm=l.hour*2+l.minute//30;dow=l.dayofweek;day=l.tz_localize(None).normalize();go=day.isin(list(G));yr=l.year.values
    for dur in(2,4,6,8,12,16,24,48):
        r=(L.shift(-dur)-L).values;c=(H+H.shift(-dur)).values
        for t in range(0,48,2 if z!='Asia/Tokyo' else 1):
            b=(hm==t)&(dow<5)
            for cn,cm in(('all',b),('gotobi',b&go),('mon',b&(dow==0)),('fri',b&(dow==4))):
                for j,p in enumerate(P.columns):
                    g=r[cm,j];k=c[cm,j];y=yr[cm]
                    for sd in(1,-1):rows.append((f'{p} {z[-6:]} {t//2:02d}:{t%2*30:02d} {dur/2:g}h {cn} {"L" if sd>0 else "S"}',*st(sd*g-k,y)))
A=pd.DataFrame(rows,columns='cfg dn dm dt vn vm vt'.split());A.to_parquet(R+'/work_g/clock.parquet')
def rep(A,nm):
    E=A[(A.dn>=150)&(A.vn>=100)];print(f'== {nm}: {len(A)} configs, eligible {len(E)}; design t>3: {(E.dt>3).sum()}, of those validate>0: {(E[E.dt>3].vm>0).mean():.2f}, both t>3: {((E.dt>3)&(E.vt>3)).sum()}, both t<-... mirror n/a; expected max |t| under null ~{np.sqrt(2*np.log(max(len(E),2))):.1f}')
    print(E.sort_values('dt',ascending=False).head(12).round(2).to_string(index=False));B=E[(E.dt>2.5)&(E.vt>2.5)].assign(m=lambda x:x[['dt','vt']].min(axis=1)).sort_values('m',ascending=False);print('-- both >2.5:',len(B));print(B.head(25).round(2).to_string(index=False))
rep(A,'clock')
# module 2
rows=[];l=full.tz_convert('America/New_York');hm=l.hour*2+l.minute//30;dow=l.dayofweek;yr=l.year.values
jp=[p for p in P.columns if 'jpy' in p];us=[p for p in P.columns if p.endswith('usd') or p=='usdjpy']
Lf=L.ffill(limit=110)
for lb in(2,8,24,48,240,960):
    m=Lf-Lf.shift(lb);
    for t in range(0,48,4):
        b=(hm==t)&(dow<5);mb=m[b];z=mb/mb.rolling(250,min_periods=100).std().shift(1)
        for dur in(8,16,24,46):
            r=(L.shift(-dur)-L)[b];c=(H+H.shift(-dur))[b]
            for th in(0,1,2):
                s=np.sign(z).where(z.abs()>th)
                for gn,g in(('allpairs',list(P.columns)),('jpy',jp),('usd',us)):
                    f=(s*r)[g];n=s[g].where(r[g].notna()).notna().sum(axis=1);w=n>0
                    for sd in(1,-1):rows.append((f'lookback {lb/2:g}h at NY{t//2:02d} hold {dur/2:g}h z>{th} {gn} {"follow" if sd>0 else "fade"}',*st(((sd*f-c[g]).mean(axis=1))[w].values,yr[b][w.values])))
A=pd.DataFrame(rows,columns='cfg dn dm dt vn vm vt'.split());A.to_parquet(R+'/work_g/mom.parquet');rep(A,'momentum')
