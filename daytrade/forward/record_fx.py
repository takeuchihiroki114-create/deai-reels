"""Forward (paper) record of two frozen FX clock rules. No orders. Yahoo quotes; cost charged: 0.8 pip round trip. Only finished trades are logged.
X1 EURUSD short 10:00->13:00 London, Mon-Fri.  X2 USDJPY long 01:30->09:30 Tokyo on gotobi days (Japanese bank business days).
--check1h : compare X1 prices from Yahoo hourly history with a csv (date,ret_bp) given as 2nd arg."""
import sys,os;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,os.path.join(H,'..','fx','work_fx3'),os.path.join(H,'..','fx','src')]
import json,time,urllib.request,urllib.parse,numpy as np,pandas as pd
START='2026-12-28';COST=.8
def holidays():   # reuse the verified calendar helpers without loading price code
    src=open(os.path.join(H,'..','fx','work_fx3','c3.py')).read().split('# ---------- calendars')[1];ns={'pd':pd,'np':np};exec(src,ns);b=pd.bdate_range('2026-12-01','2027-12-31');b=b[~b.isin(list(ns['JH']))];return ns['gotobi'](b)[0]
def px(s,q='interval=5m&range=60d'):
    for k in range(5):
        try:
            u=f'https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(s)}?{q}';j=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=40))['chart']['result'][0]
            return pd.Series(j['indicators']['quote'][0]['open'],index=pd.to_datetime(j['timestamp'],unit='s',utc=True),dtype=float).dropna().sort_index()
        except Exception:time.sleep(3*2**k)
    sys.exit('DATA PROBLEM: '+s+'; nothing recorded')
def at(s,t,tol='10min'):
    w=s[(s.index>=t)&(s.index<=t+pd.Timedelta(tol))];return (w.iloc[0],w.index[0]) if len(w) else (np.nan,None)
def main():
    now=pd.Timestamp.now(tz='UTC');f=H+'/trades_fx.csv';A=pd.read_csv(f) if os.path.exists(f) else pd.DataFrame(columns=['date','rule']);done=set(zip(A.date,A.rule));G=holidays();out=[]
    R=(('X1_EURUSD_short','EURUSD=X','Europe/London','10:00','13:00',-1,.0001,None),('X2_USDJPY_gotobi','JPY=X','Asia/Tokyo','01:30','09:30',1,.01,G))
    for nm,s,z,a,b,sd,pip,days in R:
        p=px(s)
        for d in pd.bdate_range(START,now.tz_convert(z).date()):
            k=str(d)[:10];t0,t1=[pd.Timestamp(f'{k} {x}',tz=z).tz_convert('UTC') for x in(a,b)]
            if (k,nm) in done or (days is not None and d not in days) or now<t1+pd.Timedelta('20min'):continue
            e,x=at(p,t0)[0],at(p,t1)[0]
            if np.isnan(e) or np.isnan(x):print('missing price',k,nm,'(market holiday or gap; retried next run)');continue
            g=sd*(x-e)/pip;out.append(dict(date=k,rule=nm,entry=round(e,5),exit=round(x,5),gross_pips=round(g,2),net_pips=round(g-COST,2),net_bp=round((g-COST)*pip/e*1e4,2)))
    if out:A=pd.concat([A,pd.DataFrame(out)],ignore_index=True) if len(A) else pd.DataFrame(out);A.sort_values(['date','rule']).to_csv(f,index=False);print(pd.DataFrame(out).to_string(index=False))
    else:print('FX: no new finished trade')
    o=['# FX forward record (paper, net of 0.8 pip)','','|rule|trades|win %|avg pips|total pips|t|','|---|---|---|---|---|---|']
    for nm in(r[0] for r in R):
        x=A[A.rule==nm].net_pips.astype(float) if len(A) else pd.Series(dtype=float);o.append(f'|{nm}|{len(x)}|'+(f'{(x>0).mean()*100:.1f}|{x.mean():+.2f}|{x.sum():+.1f}|'+(f'{x.mean()/x.std()*len(x)**.5:+.2f}|' if len(x)>2 else '-|') if len(x) else '-|-|-|-|'))
    open(H+'/SUMMARY_FX.md','w').write('\n'.join(o)+'\n');print('\n'.join(o))
if __name__=='__main__':
    if len(sys.argv)>2:
        r=pd.read_csv(sys.argv[2],index_col=0).iloc[:,0];p=px('EURUSD=X','interval=1h&range=730d');o={}
        for d in r.index:
            a,b=[at(p,pd.Timestamp(f'{d} {x}',tz='Europe/London').tz_convert('UTC'),'1min')[0] for x in('10:00','13:00')];o[d]=-np.log(b/a)*1e4
        z=pd.concat([r,pd.Series(o)],axis=1).dropna();print('X1 yahoo vs sealed: n',len(z),'corr',round(z.corr().iloc[0,1],4),'mean diff bp',round((z.iloc[:,1]-z.iloc[:,0]).mean(),2),'median abs diff',round((z.iloc[:,1]-z.iloc[:,0]).abs().median(),2))
    else:main()
