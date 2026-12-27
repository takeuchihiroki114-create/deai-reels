import sys,os;os.environ['DT_DATA']='SEALED';sys.path.insert(0,'src');from lib import *
d=daily();g=lambda x:x.groupby(d.sym,sort=False)
tr=((np.maximum(d.high,d.pc)-np.minimum(d.low,d.pc))/d.pc).astype(float);d['atr']=g(g(tr).rolling(20).mean().reset_index(level=0,drop=True).reindex(d.index)).shift(1)
d=d[(d.to20>=1e9)&d.ok&(d.pc>=100)&d.atr.notna()].copy();d['gap']=d.open/d.pc-1;D=d.date.unique()
nk=d.date.map(index_prev('NKD=F',D).ret);sp=d.date.map(index_prev('^GSPC',D).ret)
z=d[(d.gap<=-.05)&(d.gap>-.15)].assign(nk=nk,sp=sp);z['r']=z.groupby('date').gap.rank(method='first');z.to_parquet('work_i/pool.parquet')
c=z.close/z.open-1;H=z.high/z.open-1;L=z.low/z.open-1
def ex(k):
    if k=='close':return c
    if k.startswith('TP'):t=float(k[2:])/100;return pd.Series(np.where(H>t,t,c),z.index)
    if k.startswith('SL'):s=float(k[2:])/100;return pd.Series(np.where(L<=-s,-s-.002,c),z.index)          # stop first, 0.2% extra slip
    if k=='RR1ATR':return pd.Series(np.where(-L>=z.atr,-z.atr-.002,np.where(H>z.atr,z.atr,c)),z.index)
P=(('2010','2020'),('2020','2025-07'),('2025-07','2099'));n=0
for sn,s in(('nk<-1.5',z.nk<-.015),('sp<-1.5',z.sp<-.015),('sp<-2',z.sp<-.02),('both nk<-1.5&sp<-1.5',(z.nk<-.015)&(z.sp<-.015)),('either',(z.nk<-.015)|(z.sp<-.015))):
    for N in(5,10):
        for e in('TP2','TP4','close','SL5','SL8','RR1ATR'):
            q=z[s&(z.r<=N)].assign(ret=ex(e));o=[]
            for a,b in P:
                y=q[(q.date>=a)&(q.date<b)];r=y.ret-.002;dy=r.groupby(y.date).sum()/N   # fixed 1/N slots, cash if fewer names; cost .2%
                o.append(f'd{len(dy):3d} w{(r>0).mean()*100:4.0f} trade{r.mean()*1e4:+5.0f} day{dy.mean()*1e4:+5.0f} t{dy.mean()/dy.std()*len(dy)**.5:+.1f} min{dy.min()*100:+.1f}')
            n+=1;print(f'{sn:21s} N{N:2d} {e:6s} |',' | '.join(o))
print(n,'configs')
