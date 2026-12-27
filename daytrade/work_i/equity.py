import sys;sys.path.insert(0,'src');import numpy as np,pandas as pd
z=pd.read_parquet('work_i/pool.parquet');z=z[z.nk<-.015].copy();z['c']=z.close/z.open-1;z['H']=z.high/z.open-1
def ret(q,slip,tp=.04):          # slip: worse fill at entry; TP limit relative to own fill; +0.1% other cost
    px=1+slip;return np.where(q.H>px*(1+tp)-1,tp,(1+q.c)/px-1)-.001
P=(('2010','2020'),('2020','2025-07'),('2025-07','2099'),('2010','2099'))
def eq(q,r,lev=1,cap=None,N=5):
    e=cap or 1.;E=[];rd=[]
    for dt,g in q.assign(r=r).groupby('date'):
        s=e*lev/N;w=np.full(len(g),s) if not cap else np.floor(s/(g.open.values*100))*100*g.open.values
        p=(w*g.r.values).sum();rd.append(p/e);e+=p;E.append(e)
    E=np.array([cap or 1.]+E);return E[-1]/E[0],(E/np.maximum.accumulate(E)-1).min(),np.array(rd)
def line(q,r,lev=1,cap=None):
    o=[]
    for a,b in P:
        k=((q.date>=a)&(q.date<b)).values;f,dd,rd=eq(q[k],r[k],lev,cap);Y=(min(pd.Timestamp(b),pd.Timestamp('2026-12-26'))-pd.Timestamp(a)).days/365.25
        o.append(f'{(f**(1/Y)-1)*100:+5.1f}%/yr DD{dd*100:5.1f} worst{rd.min()*100:5.1f}')
    return ' | '.join(o)
t=z[z.r<=5];print('periods: 2010-19 | 2020-25H1 | 2025H2-26 | ALL')
for s in(0,.002,.003,.005,.0075,.01):print(f'entry slip {s*100:.2f}%',line(t,ret(t,s)))
for l in(.5,1,1.5,2,3):print(f'leverage {l} slip0.2%',line(t,ret(t,.002),l))
for c in(1e6,3e6,1e7):print(f'100-share lots, capital {c/1e4:.0f}man, lev1 / lev2:',line(t,ret(t,.002),1,c),'//',line(t,ret(t,.002),2,c))
# selection error: rank on gap observed with noise / purely random 5 among qualifiers
rng=np.random.default_rng(0)
for lab,nz in(('rank noise 1%',.01),('rank noise 3%',.03),('random 5',9)):
    R=[]
    for _ in range(30):
        k=(z.gap+rng.normal(0,nz,len(z))).groupby(z.date).rank(method='first')<=5;q=z[k];r=ret(q,.002);R.append([eq(q[(q.date>=a)&(q.date<b)],r[((q.date>=a)&(q.date<b)).values])[0]**(365.25/(min(pd.Timestamp(b),pd.Timestamp('2026-12-26'))-pd.Timestamp(a)).days)-1 for a,b in P])
    print(lab,'mean %/yr',np.round(np.mean(R,0)*100,1),'worst run',np.round(np.min(R,0)*100,1))
r=ret(t,.002);y=t.assign(r=r).groupby(t.date.dt.year);print('by year sum of day returns %',{k:round(g.r.sum()/5*100,1) for k,g in y})
u=t.assign(r=r);D=u.groupby('date').r.sum()/5;v=D.values;b=np.array([rng.choice(v,len(v)) for _ in range(20000)])
print('mean day bp %.0f'%(v.mean()*1e4),'t %.2f'%(v.mean()/v.std()*len(v)**.5),'days/yr %.1f'%(len(v)/17),'P(3y window<0) %.3f'%(rng.choice(v,(20000,51)).sum(1)<0).mean(),'P(1y<0) %.3f'%(rng.choice(v,(20000,17)).sum(1)<0).mean())
B=np.cumprod(1+b,1);dd=(B/np.maximum.accumulate(B,1)-1).min(1);B2=np.cumprod(1+2*b,1);d2=(B2/np.maximum.accumulate(B2,1)-1).min(1);print('bootstrap 17y maxDD median/95%% lev1 %.1f/%.1f lev2 %.1f/%.1f'%tuple(np.percentile(x,q)*100 for x in(dd,d2) for q in(50,5)))
print('drop best 10 days: mean bp %.0f'%(np.sort(v)[:-10].mean()*1e4),'trade avg bp %.0f win %.1f%% worst trade %.1f%%'%(r.mean()*1e4,(r>0).mean()*100,r.min()*100),'survivorship: share of trades that would need to be -20%% losers to kill it %.1f%%'%(r.mean()/(r.mean()+.20)*100))
