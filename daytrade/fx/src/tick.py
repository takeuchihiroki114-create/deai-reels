"""Dukascopy ticks -> 1m bid OHLC + ask OHLC + mean spread, bar-start UTC. Raw file deleted after conversion. All output goes to SEALED."""
import sys,os,pandas as pd,urllib.request,time
def one(a):
    p,m=a;o=f'SEALED/tick1m/{p}_{m}.parquet'
    if os.path.exists(o):return
    f=f'raw/tick/{p}_{m}.parquet';u=f'https://huggingface.co/datasets/expected-value/dukascopy-ticks/resolve/main/{p}/{m}.parquet'
    for k in range(5):
        try:urllib.request.urlretrieve(u,f);d=pd.read_parquet(f,columns=['ask','bid']);break
        except Exception as e:
            if k==4:print('FAIL',a,e);return
            time.sleep(3*2**k)
    r=d.resample('1min',label='left',closed='left');b=r.bid.ohlc();x=r.ask.ohlc().add_prefix('a_');b=b.join(x).join((d.ask-d.bid).resample('1min').median().rename('spr')).dropna()
    b.astype('float32' if 0 else 'float64').to_parquet(o);os.remove(f)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    os.makedirs('SEALED/tick1m',exist_ok=True)
    M=[f'{y}_{m:02d}' for y in(2024,2025,2026) for m in range(1,13) if not(y==2026 and m>8)]
    J=[(p,m) for p in 'usd_jpy eur_usd gbp_usd eur_jpy gbp_jpy aud_jpy aud_usd chf_jpy nzd_usd'.split() for m in M]
    with ProcessPoolExecutor(4) as e:list(e.map(one,J))
    print('done',len(os.listdir('SEALED/tick1m')),'of',len(J))
