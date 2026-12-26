"""NOT a finalist (see REPORT.md): best honest cell found, frozen so it can be scored once on unseen 5-minute sessions.
Three-white-soldiers fade, SHORT: 15m bars; three rising up-candles (closes rising, each body > 0.5 x mean 20-bar range) -> sell next 15m bar open.
Max 5/day: earliest signals first, ties by past 20d median turnover. TP 1% / SL 1%, else official close. Reads m5.parquet + daily_for_m5.parquet from lib.DATA (needs >=25 earlier 15m bars per symbol)."""
from prep import *
from sig import build,NAMES
def trades():
    x=load('m15');_i=NAMES.index('soldiers3');s=build(x,'m15')[0][:,_i];n=len(x);did=x.did.values;u=x.univ.values
    has=np.zeros(n,bool);has[:-1]=(did[1:]==did[:-1])&u[1:];e=np.flatnonzero(s&has)
    t=pd.DataFrame({'e':e,'did':did[e],'date':x.date.values[e],'hm':x.hm.values[e],'to':-x.to20.values[e]}).drop_duplicates('did').sort_values(['date','hm','to']).groupby('date').head(5)
    j=t.e.values+1;T=x.loc[j,['sym','date','k']].reset_index(drop=True).assign(side=-1,px=x.open.values[j],at_open=True,dclose=x.dc.values[j],hm=x.hm.values[j])
    return sim(T,x[['sym','date','open','high','low']],.01,.01)
if __name__=='__main__':
    t=trades();ds=np.sort(pd.unique(t.date))
    for c in(.001,.002):
        r=t.ret-c;print(c,'all',stats(t,c),'avgR',round((r/.01).mean(),3),'TPshare',round((t.why==1).sum()/(t.why>0).sum(),3),'timeout',round((t.why==0).mean(),3))
    print(stats(t[t.date<'2026-10-22']),stats(t[t.date>='2026-10-22']))
