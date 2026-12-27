import re
src=open('work_i/night.py').read().split("print('A) panic")[0];exec(src)
# TSE daily limit width table by base price (prev close). Split-adjusted history blurs the base, so also use close==high tests.
B=[100,200,500,700,1000,1500,2000,3000,5000,7000,10000,15000,20000,30000,50000,70000,100000,150000,200000,300000,500000,700000,1000000]
W=[30,50,80,100,150,300,400,500,700,1000,1500,3000,4000,5000,7000,10000,15000,30000,40000,50000,70000,100000,150000,300000]
d['lim']=d.pc+np.array(W)[np.searchsorted(B,d.pc.values,side='right')]
d['atlim']=d.close>=d.lim*.999;d['ch']=d.close>=d.high*.9999
u=d[d.dr>.08];print('up>8%%: closes at limit %.0f%%, close==high %.0f%%'%(u.atlim.mean()*100,u.ch.mean()*100),'| of picked top5:',end=' ')
k=u[(-u.dr).groupby(u.date).rank(method='first')<=5];print('at limit %.0f%% close==high %.0f%%'%(k.atlim.mean()*100,k.ch.mean()*100))
sp=lambda q,m:(q.assign(x=q.no/q.close-1)[m&q.good].x.agg(['size','mean']).round(4).to_dict())
print('gross next-open return: at limit',sp(k,k.atlim),'close==high not limit',sp(k,k.ch&~k.atlim),'tradable',sp(k,~k.ch&~k.atlim))
fm=lambda a:' | '.join(f'd{x[0]:4d} w{x[1]:3.0f} tr{x[2]:+4.0f} day{x[3]:+4.0f} t{x[4]:+.1f} min{x[5]:+.0f} yr{x[6]:+.0f}%' for x in a)
for fn,f in {'up>5%':d.dr>.05,'up>8%':d.dr>.08,'up>12%':d.dr>.12,'ibs>.9&up>3%':(d.ibs>.9)&(d.dr>.03),'ibs.7-.95&up>5%':d.ibs.between(.7,.95)&(d.dr>.05)}.items():
    for xn,x in {'ALL (untradable incl.)':True,'excl limit':~d.atlim,'excl limit & close==high':~d.atlim&~d.ch,'excl & >=3% below limit':(d.close<d.lim*.97)&~d.ch}.items():
        q=d[f&x];q=q[(-q.dr).groupby(q.date).rank(method='first')<=5];rep(f'{fn} {xn}',q,q.no/q.close-1)
for n,a in res:print(f'{n:42s}',fm(a))
