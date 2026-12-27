"""Module 3: breakouts with small stop / large or no target, exits on 1m bars, flat same day 16:50 NY or by next FX day's 16:50. Net R and bp."""
import sys;R0='.';sys.path[:0]=[R0+'/src'];import fxlib as F,numpy as np,pandas as pd;from numba import njit
@njit
def go(bo,bh,bl,ao,ah,al,ny,dn,s0,s1,e1,up,dnl,st,tr,slip,follow):
    # per day: from bar s0 to s1 watch levels; enter on stop at first touch (1 trade/day); exit stop st, target tr*st, else close at e1
    n=len(s0);out=np.full(n,np.nan);sd=np.zeros(n)
    for i in range(n):
        if not(up[i]>0) or not st[i]>0:continue
        for j in range(s0[i],s1[i]):
            L=ah[j]>=up[i];S=bl[j]<=dnl[i]
            if L and S:break
            if L or S:
                if (L and ao[j]>up[i]+st[i]*.3) or (S and bo[j]<dnl[i]-st[i]*.3):break
                d=1 if L else -1
                if follow<0:d=-d
                px=(max(ao[j],up[i]) if L else min(bo[j],dnl[i]));
                if follow<0:px=(bh[j]*0+max(bo[j],up[i]-(ao[j]-bo[j])) if L else min(ao[j],dnl[i]+(ao[j]-bo[j])))
                r=np.nan
                for q in range(j,e1[i]):
                    if d>0:
                        if bl[q]<=px-st[i]:r=(min(bo[q],px-st[i]) if q>j else px-st[i])-px;break
                        if q>j and bh[q]>=px+tr*st[i]:r=tr*st[i];break
                    else:
                        if ah[q]>=px+st[i]:r=px-(max(ao[q],px+st[i]) if q>j else px+st[i]);break
                        if q>j and al[q]<=px-tr*st[i]:r=tr*st[i];break
                if np.isnan(r):
                    q=e1[i]-1;r=(bo[q]-px) if d>0 else (px-ao[q])
                out[i]=(r-slip)/st[i];sd[i]=d;break
    return out,sd
rows=[];Rk={}
for p in F.PAIRS:
    d=F.load(p);v=lambda c:d[c].values.astype(float);A=[v(c) for c in('open','high','low','a_open','a_high','a_low')];ny=d.ny.values.astype(np.int64)
    dy=d.day.values.astype('datetime64[D]').astype(np.int64);f=np.flatnonzero(np.r_[True,dy[1:]!=dy[:-1]]);l=np.r_[f[1:],len(dy)];k=(l-f)>300;f,l=f[k],l[k]
    hi=np.maximum.reduceat(A[1],np.ravel(np.c_[f,l-1]))[::2];lo=np.minimum.reduceat(A[2],np.ravel(np.c_[f,l-1]))[::2];cl=d.close.values[l-1];D=pd.DataFrame(dict(h=hi,l=lo,c=cl),index=dy[f])
    atr=(np.maximum(D.h,D.c.shift())-np.minimum(D.l,D.c.shift())).rolling(20).mean().shift(1).values
    # minute-of-FX-day offsets, 17:00 NY = 0
    fm=(ny+420)%1440;at=lambda m:np.array([a+np.searchsorted(fm[a:b],m) for a,b in zip(f,l)])
    T={m:at(m) for m in(60,420,540,600,840,900,960,1430)}   # 18:00,00:00,02:00,03:00,07:00,08:00,09:00,16:50 NY
    rg=lambda a,b:(np.array([A[1][x:y].max() if y>x else np.nan for x,y in zip(T[a],T[b])]),np.array([A[2][x:y].min() if y>x else np.nan for x,y in zip(T[a],T[b])]))
    asia,lon=rg(60,540),rg(540,900);sf=lambda n,fn:getattr(D[fn[0]].rolling(n),fn[1])().shift(1).values
    LV={'asia@02':(asia,540),'london@08':(lon,900),'pday@18':((sf(1,('h','max')),sf(1,('l','min'))),60),'pday@02':((sf(1,('h','max')),sf(1,('l','min'))),540),'20d@18':((sf(20,('h','max')),sf(20,('l','min'))),60),'5d@18':((sf(5,('h','max')),sf(5,('l','min'))),60),
     'open+.5atr@18':((A[0][f]+.5*atr,A[0][f]-.5*atr),60),'open+.25atr@02':((A[0][T[540].clip(max=len(ny)-1)]+.25*atr,A[0][T[540].clip(max=len(ny)-1)]-.25*atr),540)}
    nxt=np.r_[T[1430][1:],T[1430][-1]]
    for ln,((U,Lw),s) in LV.items():
        U,Lw=[np.nan_to_num(x) for x in(U,Lw)]
        for sk in(.15,.3,.6,1.):
            for tr in(2,4,99):
                for hn,e1 in(('day',T[1430]),('next',nxt)):
                    for fo in(1,-1):
                        r,_=go(*A,ny,dy,T[s],T[1430],e1,U,Lw,np.nan_to_num(sk*atr),float(tr),F.SLIP*F.pip(p),fo);Rk.setdefault((ln,sk,tr,hn,fo),[]).append(pd.Series(r,index=D.index))
    print(p,end=' ',flush=True)
def ct(x):   # pooled over pairs, clustered by day
    S=x.sum(axis=1).values;c=x.notna().sum(axis=1).values;m=S.sum()/c.sum();return int(c.sum()),m,S.sum()/np.sqrt(((S-m*c)**2).sum())
cut=16801;keep={}
for k,x in Rk.items():
    x=pd.concat(x,axis=1);x.columns=F.PAIRS;a,b=x[x.index<cut],x[x.index>=cut];rows.append((f'{k[0]} stop{k[1]}atr target{k[2]}R {k[3]} {"follow" if k[4]>0 else "fade"} ALL',*ct(a),*ct(b),(x>0).sum().sum()/x.notna().sum().sum()*100))
    for p in F.PAIRS:rows.append((f'{k[0]} stop{k[1]}atr target{k[2]}R {k[3]} {"follow" if k[4]>0 else "fade"} {p}',*ct(a[[p]]),*ct(b[[p]]),(x[p]>0).sum()/x[p].notna().sum()*100))
Z=pd.DataFrame(rows,columns='cfg dn dm dt vn vm vt win'.split());Z.to_parquet(R0+'/work_g/brk.parquet');q=Z.cfg.str.endswith('ALL')
print('\nconfigs',len(Z),'design t>3',(Z.dt>3).sum(),'both t>3',((Z.dt>3)&(Z.vt>3)).sum());print('POOLED top by design');print(Z[q].sort_values('dt',ascending=False).head(12).round(3).to_string(index=False))
print('SINGLE top by design');print(Z[~q].sort_values('dt',ascending=False).head(12).round(3).to_string(index=False));print('both>2');print(Z[(Z.dt>2)&(Z.vt>2)].sort_values('dt',ascending=False).head(20).round(3).to_string(index=False))
