"""Final scoring. FROZEN before the seal is opened. Usage: DT_DATA=SEALED python3 src/score.py 2025-07-01 team:variant ...
PASS (RR 1:1, TP=SL=3% from the opening auction unless the team's rule fixes its own 1:1 distance):
 net win >70% on the hourly path AND avg net >0 at 0.10% and 0.20%. Also n>=30, else 'too few to judge'."""
import sys,os,importlib.util as iu
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/src')
from lib import *
start=sys.argv[1];d=daily()[['sym','date','open','high','low','close']];h=hourly()
def wl(k,n,z=1.96):
    p=k/n;c=(p+z*z/2/n)/(1+z*z/n);w=z/(1+z*z/n)*(p*(1-p)/n+z*z/4/n/n)**.5;return f'{(c-w)*100:.0f}-{(c+w)*100:.0f}%'
def show(l,q):
    for c in(.001,.002):
        s=stats(q,c)
        if s['n']==0: print(l,'n=0');return
        print(f"{l:34s} cost{c:.3f}",{k:(None if v is None else round(float(v),2)) for k,v in s.items()},'CI',wl(int((q.ret>c).sum()),len(q)))
for a in sys.argv[2:]:
    tm,v=a.split(':');p=f'{R}/work_{tm}';sys.path.insert(0,p)
    sp=iu.spec_from_file_location('fin_'+tm,p+'/finalist.py');m=iu.module_from_spec(sp);sp.loader.exec_module(m)
    t=m.trades(int(v));t=t[t.date>=start];show(a+' own exit',t)
    if tm in 'abcd':
        q=t[['sym','date','side','px']].merge(d,on=['sym','date']);q=q[(q.px/q.open-1).abs()<1e-4]
        if len(q)==0: print(a,'RR11 skipped: not an opening entry');continue
        q=q.assign(k=0,at_open=True,dclose=q.close);show(a+' RR11 3% hourly path',sim(q,h,.03,.03))
        up=np.where(q.side>0,q.high/q.px-1,1-q.low/q.px)>.03;dn=np.where(q.side>0,1-q.low/q.px,q.high/q.px-1)>=.03;z=q.side*(q.close/q.px-1)
        show(a+' RR11 3% stop-first',q.assign(ret=np.where(dn,-.03,np.where(up,.03,z))));show(a+' RR11 3% TP-first',q.assign(ret=np.where(up,.03,np.where(dn,-.03,z))))
