import pandas as pd,numpy as np,glob,os
R0,R1='2007-01-01','2024-01-01'   # research window; >=2024 stays sealed
def off(idx,zone):  # DST hours (0/1) of zone at each ts date
    d=pd.DatetimeIndex(idx.normalize().unique());z=(d+pd.Timedelta('12h')).tz_convert(zone);w={'Europe/London':0,'America/New_York':-5}[zone]
    m=pd.Series([(x.utcoffset().total_seconds()/3600)-w for x in z],index=d);return m.reindex(idx.normalize()).values
rep={}
for f in sorted(glob.glob('raw/hist/*.parquet')):
    p=os.path.basename(f)[:6];h=pd.read_parquet(f,columns=['ts','open','high','low','close']).drop_duplicates('ts').set_index('ts').sort_index()[R0:]
    eu,us=off(h.index,'Europe/London'),off(h.index,'America/New_York')
    s=h.index.to_series();q=(us==1)&(eu==0)&(h.index.dayofweek==4);g=s[q].groupby(s[q].dt.date).max();hr=pd.Series(g.dt.hour.values,index=pd.to_datetime(g.index))
    reg={y:('EU' if (v==20).mean()>.5 else 'US') for y,v in hr[hr.isin([20,21])].groupby(hr[hr.isin([20,21])].index.year)}
    use=np.array([reg.get(y,'US')=='EU' for y in range(2007,2026)])[h.index.year-2007];o=np.where(use,eu,us)
    h.index=h.index-pd.to_timedelta(o,unit='h');h=h[~h.index.duplicated()].sort_index();h.index.name='ts'
    bad=(h.high<h[['open','close']].max(axis=1)-1e-9)|(h.low>h[['open','close']].min(axis=1)+1e-9);jump=(h.close.pct_change().abs()>.02)
    h=h[~bad];h.to_parquet(f'raw/{p}_fixed.parquet');h[R0:R1].iloc[:-1 if h[R0:R1].index[-1]>=pd.Timestamp(R1,tz='UTC') else None].to_parquet(f'research/{p}.parquet')
    s=h.index.to_series();w=s[s.dt.dayofweek==4];l=w.groupby(w.dt.date).max().dt.tz_convert('America/New_York');rep[p]=(reg if p=='usdjpy' else [y for y in reg if reg[y]=='EU'],'NYclose16:5x %.3f'%((l.dt.hour==16)&(l.dt.minute>=50)).mean(),'bad',int(bad.sum()),'jumps>2%',int(jump.sum()));print(p,*rep[p])
c=pd.read_csv('raw/cal.csv',usecols=['DateTime','Currency','Impact','Event','Actual','Forecast','Previous']);c['t']=pd.to_datetime(c.DateTime,utc=True)
u=c[(c.Currency=='USD')&(c.Event=='Unemployment Claims')].copy();u['ny']=[pd.Timestamp(f'{x.date()} 08:30',tz='America/New_York').tz_convert('UTC') for x in u.t];u['s']=((u.t-u.ny).dt.total_seconds()/60).round()
print('claims shift counts',u.s.value_counts().head(6).to_dict())
u['wk']=u.t.dt.tz_localize(None).dt.to_period('W-SAT');k=u.groupby('wk').s.first();c['wk']=c.t.dt.tz_localize(None).dt.to_period('W-SAT');c['s']=c.wk.map(k);c=c[c.s.isin([0,60,-60,420,480,360,540])]
c['ts']=c.t-pd.to_timedelta(c.s,unit='min');c=c[['ts','Currency','Impact','Event','Actual','Forecast','Previous']].sort_values('ts');c[(c.ts<R1)].to_parquet('research/calendar.parquet');c.to_parquet('SEALED/calendar.parquet')
# checks: event-minute spikes after correction
h=pd.read_parquet('raw/usdjpy_fixed.parquet');r=(h.high/h.low-1);r=r[~r.index.duplicated()]
for nm in('Non-Farm Employment Change','Core CPI m/m','FOMC Statement'):
    e=c[(c.Currency=='USD')&(c.Event==nm)&(c.ts<R1)];x=[]
    for t in e.ts:
        w=r[t-pd.Timedelta('60min'):t+pd.Timedelta('60min')]
        if len(w)>60:x.append((t.year,r.get(t,np.nan)/w.median()))
    x=pd.DataFrame(x,columns=['y','m']);print(nm,'median range multiple at event minute by era',x.groupby(x.y//4*4).m.agg(['size','median']).round(1).to_dict('index'))
