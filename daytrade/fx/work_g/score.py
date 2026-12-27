import sys,os;os.environ['FX_DATA']='SEALED';sys.path.insert(0,'work_g');import finalist as f,numpy as np,pandas as pd
P=pd.read_parquet('work_g/PS.parquet');H=pd.read_parquet('work_g/HS.parquet');PR=pd.read_parquet('work_g/PR.parquet');HR=pd.read_parquet('work_g/HR.parquet')
def s(r):return f'n{len(r)} win{(r>0).mean()*100:.1f} avg{r.mean():+.2f}bp t{r.mean()/r.std()*len(r)**.5:+.2f} worst{r.min():.0f}bp'
for nm,g in(('X1 EURUSD short',f.X1),('X2 USDJPY gotobi',f.X2)):
    for x in(0,.5):
        r=g(P,H,x);print(nm,f'+{x}pip SEALED',s(r),'| by year',r.groupby(r.index.year).mean().round(2).to_dict())
        q=g(PR,HR,x);print('     research 07-15',s(q[:'2015']),'| 16-23',s(q['2016':]),'yrs>0',(q.groupby(q.index.year).mean()>0).sum(),'/17')
src=open('work_g/brk.py').read().split('def ct(x)')[0].replace('for p in F.PAIRS:',"for p in ['gbpjpy']:",1)
for sl in(.2,.7):
    ns={};exec(src.replace('rows=[];Rk={}',f'F.SLIP={sl};rows=[];Rk={{}}'),ns);r=ns['Rk'][('20d@18',.6,4,'next',1)][0].dropna();r.index=pd.to_datetime(r.index,unit='D');print('X3 GBPJPY 20d breakout slip',sl,f'n{len(r)} win{(r>0).mean()*100:.0f} avgR{r.mean():+.3f} t{r.mean()/r.std()*len(r)**.5:+.2f}',r.groupby(r.index.year).mean().round(2).to_dict())
