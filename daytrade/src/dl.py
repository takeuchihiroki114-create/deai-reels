"""usage: dl.py symbols.txt interval outfile workers"""
import sys,json,time,urllib.request,urllib.error,numpy as np,pandas as pd
from concurrent.futures import ThreadPoolExecutor
syms=[s.strip() for s in open(sys.argv[1]) if s.strip()]; iv=sys.argv[2]
q={'1d':'interval=1d&period1=1262304000&period2=1798300000','1h':'interval=1h&range=730d','5m':'interval=5m&range=60d'}[iv]
fails=[]
def get(s):
    for k in range(5):
        try:
            r=urllib.request.Request(f'https://query1.finance.yahoo.com/v8/finance/chart/{urllib.request.quote(s)}?{q}',headers={'User-Agent':'Mozilla/5.0'})
            j=json.load(urllib.request.urlopen(r,timeout=40))['chart']['result'][0]
            if 'timestamp' not in j: fails.append((s,'empty'));return None
            d=pd.DataFrame({k:j['indicators']['quote'][0][k] for k in('open','high','low','close','volume')},dtype='float64')
            d['dt']=pd.to_datetime(np.array(j['timestamp'])+32400,unit='s'); d['sym']=s
            d=d.dropna(subset=['open','close'])
            for c in('open','high','low','close'): d[c]=d[c].astype('float32')
            return d
        except urllib.error.HTTPError as e:
            if e.code in(404,400,422): fails.append((s,e.code));return None
            time.sleep(5*2**k)
        except Exception as e: time.sleep(2*2**k); err=repr(e)
    fails.append((s,'retry'));return None
with ThreadPoolExecutor(int(sys.argv[4])) as ex: o=[x for x in ex.map(get,syms) if x is not None]
D=pd.concat(o,ignore_index=True); D['sym']=D.sym.astype('category'); D.to_parquet(sys.argv[3])
print(len(syms),'req',len(o),'ok',len(D),'rows fails',len(fails),fails[:8])
