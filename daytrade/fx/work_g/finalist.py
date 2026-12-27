"""FROZEN before scoring. net bp per trade; x = extra round-trip cost in pips. X1 EURUSD short London 10:00->13:00 Mon-Fri. X2 USDJPY long 01:30->09:30 Tokyo on gotobi days. X3 GBPJPY: brk.py '20d@18 stop0.6atr target4R next follow'."""
import sys,os;R='.';sys.path[:0]=[R+'/work_fx3',R+'/src'];import numpy as np,pandas as pd;from c3 import JH,gotobi
def clock(P,H,p,z,hm,n,side,days=None,x=0.):
    f=pd.date_range(P.index[0],P.index[-1],freq='30min');m,h=P[p].reindex(f),H[p].reindex(f);l=f.tz_convert(z);k=(l.hour*100+l.minute==hm)&(l.dayofweek<5)
    d=l.tz_localize(None).normalize()
    if days is not None:k&=d.isin(list(days))
    r=(side*np.log(m.shift(-n)/m)*1e4-h-h.shift(-n)-x*(.01 if 'jpy' in p else .0001)/m*1e4);return pd.Series(r[k].values,index=d[k]).dropna()
def G():return gotobi(pd.DatetimeIndex([q for q in pd.bdate_range('2006-12-01','2027-12-31') if q not in JH]))[0]
def X1(P,H,x=0.):return clock(P,H,'eurusd','Europe/London',1000,6,-1,None,x)
def X2(P,H,x=0.):return clock(P,H,'usdjpy','Asia/Tokyo',130,16,1,G(),x)
