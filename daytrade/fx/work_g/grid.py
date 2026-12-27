"""30-min grid of mid prices + half-spread per pair (research unless FX_DATA=SEALED). bp returns."""
import sys,os;R='.';sys.path[:0]=[R+'/src',R+'/work_fx3'];import fxlib as F,numpy as np,pandas as pd
def grid():
    P={};S={}
    for p in F.PAIRS:
        d=F.load(p);m=(d.open+d.a_open)/2;h=(d.a_open-d.open)/2+.1*F.pip(p)     # half spread + 0.1 pip per side
        k=d.index.floor('30min');f=~k.duplicated()&((d.index-k)<=pd.Timedelta('5min'));P[p]=pd.Series(m.values[f],k[f]);S[p]=pd.Series((h/m).values[f]*1e4,k[f])
    return pd.DataFrame(P),pd.DataFrame(S)
if __name__=='__main__':
    P,S=grid();s='S' if os.environ.get('FX_DATA')=='SEALED' else 'R';P.to_parquet(f'{R}/work_g/P{s}.parquet');S.to_parquet(f'{R}/work_g/H{s}.parquet');print(P.shape,S.median().round(2).to_dict())
