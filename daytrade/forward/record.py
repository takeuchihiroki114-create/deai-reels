"""Forward (paper) record of the two frozen rules. No orders are placed.
  python3 daytrade/forward/record.py            record every finished session since START not yet logged
  python3 daytrade/forward/record.py --check D  dry run: print trades from date D on, write nothing
Rules live in work_d/finalist.py (variant 1) and work_f2/finalist.py (variant 1) and must not be edited."""
import sys,os,json,time,urllib.request,urllib.parse,urllib.error,datetime as dt
from concurrent.futures import ThreadPoolExecutor
import numpy as np,pandas as pd
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));F=R+'/forward';C=F+'/cache';os.makedirs(C,exist_ok=True)
START='2026-12-28';fails=[]
def get(s,q):
    for k in range(5):
        try:
            u=f'https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(s)}?{q}'
            j=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=40))['chart']['result'][0]
            if 'timestamp' not in j:return None
            d=pd.DataFrame({c:j['indicators']['quote'][0][c] for c in('open','high','low','close','volume')},dtype='float64')
            d['dt']=pd.to_datetime(np.array(j['timestamp']),unit='s',utc=True).tz_convert(j['meta']['exchangeTimezoneName']).tz_localize(None);d['sym']=s   # exchange-local time, DST aware
            d=d.dropna(subset=['open','close']);d['date']=d.dt.dt.normalize().astype('datetime64[ns]');return d
        except urllib.error.HTTPError as e:
            if e.code in(400,404,422):return None
            time.sleep(4*2**k)
        except Exception:time.sleep(2*2**k)
    fails.append(s)
def many(S,q,w=8):
    with ThreadPoolExecutor(w) as ex:return [x for x in ex.map(lambda s:get(s,q),S) if x is not None and len(x)]
def main():
    chk=sys.argv[2] if len(sys.argv)>2 and sys.argv[1]=='--check' else None;start=pd.Timestamp(chk or START)
    now=dt.datetime.now(dt.timezone.utc)+dt.timedelta(hours=9)
    lastok=pd.Timestamp(now.date())-pd.Timedelta(days=0 if now.hour>=16 else 1)
    cal=get('^N225','interval=1d&range=6mo');cal=sorted(x for x in cal.date.unique() if start<=x<=lastok)
    logf=F+'/days.csv';done=set(pd.read_csv(logf).date) if os.path.exists(logf) and not chk else set()
    todo=[x for x in cal if str(x)[:10] not in done]
    if not todo:print('NO NEW SESSION (holiday or already recorded)');return
    S=open(R+'/src/symbols.txt').read().split();D=many(S,'interval=1d&range=6mo');n=len(D)
    if n<3400 or len(fails)>40:sys.exit(f'DATA PROBLEM: only {n} symbols, {len(fails)} failures; nothing recorded')
    d=pd.concat(D,ignore_index=True).drop_duplicates(['sym','date'],keep='last').sort_values(['sym','date']);g=d.groupby('sym')
    for c in('open','high','low','close'):d[c]=d[c].astype('float32')
    d['pc']=g.close.shift(1);d['to20']=(d.close*d.volume).groupby(d.sym).transform(lambda x:x.rolling(20).median().shift(1))
    ok=(d.high>=d[['open','close']].max(axis=1)*.9999)&(d.low<=d[['open','close']].min(axis=1)*1.0001)&(d.low>0)&((d.open/d.pc-1).abs()<.35)&((d.close/d.open-1).abs()<.5)
    d['ok']=ok&(d.volume>0)
    for x in todo:
        m=(d.date==x).sum()
        if m<3000:sys.exit(f'DATA PROBLEM: {str(x)[:10]} has only {m} symbols so far; nothing recorded')
    d[d.sym.isin(g.to20.max()[lambda s:s>=5e8].index)].drop(columns='dt').to_parquet(C+'/daily.parquet')
    I=many(['NKD=F','^GSPC'],'interval=1d&range=6mo',2);assert len(I)==2,'index data missing'
    pd.concat(I).drop_duplicates(['sym','date'],keep='last').to_parquet(C+'/idx.parquet')
    os.environ['DT_DATA']='forward/cache';sys.path.insert(0,R+'/src');import lib,importlib.util as iu
    def rule(p):
        s=iu.spec_from_file_location(p,f'{R}/{p}/finalist.py');m=iu.module_from_spec(s);s.loader.exec_module(m);return m.trades(1)
    out=[]
    for nm,p in(('tool_TP2_nostop','work_d'),('RR11_1ATR','work_f2')):
        t=rule(p);t=t[t.date.isin(todo)].copy()
        if not len(t):continue
        t['rule']=nm;t['ret_daily']=t.ret;t['method']='daily'
        if nm=='RR11_1ATR':                                   # order of touch from 5-minute bars, else stop-first on daily
            m5=many(sorted(t.sym.unique()),'interval=5m&range=60d',4)
            if m5:
                m5=pd.concat(m5);q=t[['sym','date','side','px','atr']].merge(m5[['sym','date']].drop_duplicates(),on=['sym','date']).merge(d[['sym','date','close']].rename(columns={'close':'dclose'}),on=['sym','date']).assign(k=0,at_open=True)
                if len(q):
                    z=lib.sim(q,m5.sort_values(['sym','dt']),q.atr.values,q.atr.values).set_index(['sym','date']).ret
                    key=pd.MultiIndex.from_frame(t[['sym','date']]);v=z.reindex(key).values;h=~np.isnan(v);t['ret']=np.where(h,v,t.ret_daily);t['method']=np.where(h,'5m','daily')
        out.append(t)
    cols=['date','rule','sym','px','gap','ret','ret_daily','method'];T=pd.concat(out)[cols].copy() if out else pd.DataFrame(columns=cols)
    T['net10bp']=T.ret-.001;T['win']=(T.net10bp>0).astype(int);T['date']=T.date.map(lambda x:str(x)[:10])
    nk=lib.index_prev('NKD=F',todo).ret;sp=lib.index_prev('^GSPC',todo).ret
    L=pd.DataFrame({'date':[str(x)[:10] for x in todo],'futures_pct':(nk.values*100).round(2),'sp500_pct':(sp.values*100).round(2)})
    for r in('tool_TP2_nostop','RR11_1ATR'):L['n_'+r]=[int(((T.date==x)&(T.rule==r)).sum()) for x in L.date]
    for c in('gap','ret','ret_daily','net10bp'):T[c]=T[c].astype(float).round(5)
    print(L.to_string(index=False));print(T.to_string(index=False) if len(T) else 'no trades')
    if chk:T.to_csv(C+'/check.csv',index=False);return
    trf=F+'/trades.csv';A=pd.concat([pd.read_csv(trf),T]) if os.path.exists(trf) else T
    A.drop_duplicates(['date','rule','sym'],keep='first').to_csv(trf,index=False)
    (pd.concat([pd.read_csv(logf),L]) if os.path.exists(logf) else L).to_csv(logf,index=False);summary()
def summary():
    A=pd.read_csv(F+'/trades.csv');n=len(pd.read_csv(F+'/days.csv'));o=['# Forward record (paper, net of 0.10%)','',f'Sessions checked: {n}','','|rule|trades|days|win %|avg %|worst day %|','|---|---|---|---|---|---|']
    for r in('tool_TP2_nostop','RR11_1ATR'):
        x=A[A.rule==r]
        o.append(f'|{r}|0|0|-|-|-|' if not len(x) else f"|{r}|{len(x)}|{x.date.nunique()}|{x.win.mean()*100:.1f}|{x.net10bp.mean()*100:+.2f}|{x.groupby('date').net10bp.mean().min()*100:+.2f}|")
    open(F+'/SUMMARY.md','w').write('\n'.join(o)+'\n');print('\n'.join(o))
if __name__=='__main__':main()
