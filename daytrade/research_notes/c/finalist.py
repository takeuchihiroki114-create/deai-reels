"""Team C finalists. Orders decided BEFORE 09:00 from prior-day data, entered in the opening auction, limit exit at TP, else closing auction. No stop.
variant=1 SHORT hot names: universe atr14>5%; HistGB predicts return of (short open, TP 0.2*ATR, else close); trade top 5/day with prediction >0.8%.
variant=2 LONG  same pool; HistGB predicts P(net>0) of (long open, TP 0.3*ATR, else close); trade top 5/day with probability >0.75.
Yearly walk-forward models up to 2025-06; dates from 2025-07-01 use the model frozen on data to 2025-06-30.  `python3 finalist.py train` rebuilds models.joblib (research data only)."""
import os,sys;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,os.path.join(H,'..','src')]
import numpy as np,pandas as pd,joblib,lib
from feat import feats,F
from wf import mk
ATR=.05;CFG={1:dict(side=-1,tp=.2,clf=False,thr=.008),2:dict(side=1,tp=.3,clf=True,thr=.75)};K=5;CUT=pd.Timestamp('2025-07-01');MP=os.path.join(H,'models.joblib')
def outcome(f,s,tp):
    o,h,l,c,a=[f[k].values.astype(float) for k in('open','high','low','close','atr')];T=o*(1+s*tp*a);hit=s*((h if s>0 else l)-T)>1e-6*T   # must trade through
    return np.where(hit,tp*a,s*(c/o-1)),hit
def key(d):return np.where(d>=CUT,9999,d.dt.year.values)
def train():
    f=feats();f=f[(f.atr>ATR)&(f.date<CUT)].reset_index(drop=True);y=f.date.dt.year.values;M={}
    for v,c in CFG.items():
        r=outcome(f,c['side'],c['tp'])[0];t=(r>.001).astype(int) if c['clf'] else np.clip(r,-.05,.05)
        for Y in list(range(2013,2026))+[9999]:M[v,Y]=mk('gbm',c['clf']).fit(f.loc[y<Y,F].values.astype('float32'),t[y<Y])
    joblib.dump(M,MP,compress=3)
def trades(variant=1):
    c=CFG[variant];M=joblib.load(MP);f=feats();f=f[(f.atr>ATR)&(f.date>='2013')].reset_index(drop=True);k=key(f.date);p=np.empty(len(f))
    for Y in np.unique(k):
        X=f.loc[k==Y,F].values.astype('float32');p[k==Y]=M[variant,Y].predict_proba(X)[:,1] if c['clf'] else M[variant,Y].predict(X)
    f['pred']=p;f['rk']=f.groupby('date').pred.rank(ascending=False,method='first');f['ret'],f['tp_hit']=outcome(f,c['side'],c['tp'])
    f=f[(f.rk<=K)&(f.pred>c['thr'])];f['side']=c['side'];f['px']=f.open
    return f[['sym','date','side','px','ret','close','atr','to20','pred','rk','tp_hit']].reset_index(drop=True)
if __name__=='__main__':
    if 'train' in sys.argv:assert lib.DATA.endswith('research');train()
    for v in(1,2):
        t=trades(v)
        for nm,q in(('design',t[t.date<'2020']),('validate',t[(t.date>='2020')&(t.date<CUT)]),('frozen',t[t.date>=CUT])):
            for cost in(.001,.002):print(v,nm,cost,{a:(float(b) if b is not None else None) for a,b in lib.stats(q,cost).items()})
