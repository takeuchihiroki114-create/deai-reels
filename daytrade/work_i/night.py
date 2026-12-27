import sys,os;os.environ['DT_DATA']='SEALED';sys.path.insert(0,'src');from lib import *
d=daily();S=d.sym.values;c,o,h,l=(d[k].values.astype(float) for k in('close','open','high','low'));nx=np.r_[S[1:]==S[:-1],False]
sh=lambda x:np.where(nx,np.r_[x[1:],np.nan],np.nan)
no,nc,nh,nok=sh(o),sh(c),sh(h),sh(d.ok.values.astype(float));nd=sh(d.date.values.astype('datetime64[D]').astype(float));gapd=nd-d.date.values.astype('datetime64[D]').astype(float)
d['no']=no;d['nc']=nc;d['nh']=nh;d['dr']=c/d.pc-1;d['ibs']=(c-l)/np.where(h>l,h-l,np.nan);d['oc']=c/o-1
d['good']=(nok==1)&(gapd<=11);d=d[(d.to20>=1e9)&d.ok&(d.pc>=100)].copy();d['mk']=d.groupby('date').dr.transform('mean');D=d.date.unique()
d['nk']=d.date.map(index_prev('NKD=F',D).ret);d['gap']=d.open/d.pc-1
P=(('2010','2020'),('2020','2025-07'),('2025-07','2099'));res=[]
def rep(nm,q,r,N=5,show=True):
    q=q.assign(r=r-.002);q=q[q.good];a=[]
    for x,y in P:
        k=q[(q.date>=x)&(q.date<y)];s=k.groupby('date').r.sum()/N
        a.append((len(s),(k.r>0).mean()*100,k.r.mean()*1e4,s.mean()*1e4,s.mean()/s.std()*len(s)**.5,s.min()*100,s.sum()*100/{'2010':10,'2020':5.5,'2025-07':1.5}[x]))
    res.append((nm,a))
print('A) panic-open buy: longer holds')
z=d[(d.nk<-.015)&(d.gap<=-.05)&(d.gap>-.15)].copy();z=z[z.groupby('date').gap.rank(method='first')<=5]
E={'same close':z.close/z.open-1,'TP4/close':np.where(z.high>z.open*1.04,.04,z.close/z.open-1),'next open':z.no/z.open-1,'next close':z.nc/z.open-1,'TP4 else next open':np.where(z.high>z.open*1.04,.04,z.no/z.open-1),
 'TP6 to next close':np.where(z.high>z.open*1.06,.06,np.where(z.no>z.open*1.06,z.no/z.open-1,np.where(z.nh>z.open*1.06,.06,z.nc/z.open-1)))}
for k,v in E.items():rep('A '+k,z,v)
nA=len(res)
F={'down>5%':d.dr<-.05,'down>8%':d.dr<-.08,'ibs<.1&down>3%':(d.ibs<.1)&(d.dr<-.03),'ibs>.9&up>3%':(d.ibs>.9)&(d.dr>.03),'up>8%':d.dr>.08,'all liquid':d.dr>-1}
M={'any mkt':d.mk>-1,'mkt<-1%':d.mk<-.01,'mkt<-2%':d.mk<-.02,'mkt<-3%':d.mk<-.03,'mkt>+1%':d.mk>.01}
for fn,f in F.items():
    for mn,m in M.items():
        q=d[f&m];key=q.dr if 'up' not in fn else -q.dr
        q=q[key.groupby(q.date).rank(method='first')<=5]
        for en,r in(('->open',q.no/q.close-1),('->close',q.nc/q.close-1)):rep(f'B close-buy {fn} {mn} {en}',q,r)
fm=lambda a:' | '.join(f'd{x[0]:4d} w{x[1]:3.0f} tr{x[2]:+4.0f} day{x[3]:+4.0f} t{x[4]:+.1f} min{x[5]:+.0f} yr{x[6]:+.0f}%' for x in a)
for n,a in res[:nA]:print(f'{n:30s}',fm(a))
B=res[nA:];print('B) buy at the close,',len(B),'configs; positive in all 3:',sum(all(x[2]>0 for x in a) for _,a in B));print(' top 14 by DESIGN t')
for n,a in sorted(B,key=lambda x:-x[1][0][4])[:14]:print(f'{n:48s}',fm(a))
