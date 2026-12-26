"""Team D finalists, parameters FROZEN. trades(variant) -> sym,date,side,px,exit,ret(GROSS),tp_hit. Reads only through lib.
Economic reason: overnight futures panic is overshot in the opening auction; the forced sellers finish early and the deepest gappers bounce the same day.
variant 1 (main): day filter = Nikkei futures NKD=F last daily return strictly before the JP date < -1.5%. Among point-in-time liquid names (to20>=1e9, pc>=100, ok)
  that open -5%..-15% vs previous close, buy the 5 deepest gaps in the opening auction; sell limit +2%; otherwise official close. No stop.
variant 2: same trade, day filter = median opening gap of the liquid universe < -1.5%, 5 deepest gaps with no minimum depth.
TP is only credited when the daily high trades THROUGH the limit, so daily bars give the exact outcome (no TP/SL order ambiguity)."""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','src'))
import lib,numpy as np,pandas as pd
NKD,DEPTH,MGAP,TP,N,MINTO,MINPX,MAXGAP=-.015,-.05,-.015,.02,5,1e9,100,-.15
def trades(variant=1):
    d=lib.daily();d=d[(d.to20>=MINTO)&d.ok&(d.pc>=MINPX)].copy();d['gap']=d.open/d.pc-1;d=d[d.gap.abs()<-MAXGAP]
    if variant==1:
        k=d.date.map(lib.index_prev('NKD=F',d.date.unique()).ret);z=d[(k<NKD)&(d.gap<=DEPTH)].copy()
    else:z=d[d.groupby('date').gap.transform('median')<MGAP].copy()
    z=z[z.gap.groupby(z.date).rank(method='first')<=N]
    T=z.open*(1+TP);hit=z.high>T*1.0001
    z=z.assign(side=1,px=z.open.astype(float),exit=np.where(hit,T,z.close),tp_hit=hit);z['ret']=z.exit/z.px-1
    return z[['sym','date','side','px','exit','ret','tp_hit','gap','to20']].sort_values(['date','gap']).reset_index(drop=True)
if __name__=='__main__':
    for v in(1,2):
        t=trades(v)
        for a,b in(('2010','2020'),('2020','2100')):
            q=t[(t.date>=a)&(t.date<b)];dw=q.groupby('date').ret.mean()
            for c in(.001,.002):print(v,a,c,{k:(round(float(x),2) if x is not None else x) for k,x in lib.stats(q,c).items()},'DAYwin %.1f'%((dw>c).mean()*100))
