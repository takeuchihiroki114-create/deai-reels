import pandas as pd,numpy as np
c=pd.read_csv('raw/cal.csv',usecols=['DateTime','Currency','Impact','Event','Actual','Forecast','Previous'])
c['date']=c.DateTime.str[:10];c['dateonly']=c.DateTime.str[11:19].eq('00:00:00');print('date-only share by year',c.groupby(c.date.str[:4]).dateonly.mean().round(2).to_dict())
c['ts']=pd.to_datetime(c.DateTime,utc=True).astype('datetime64[ns, UTC]');E=c.Event
Z={'NY':'America/New_York','LN':'Europe/London','FR':'Europe/Berlin','TK':'Asia/Tokyo','SY':'Australia/Sydney'}
R=[('USD',r'^(Non-Farm Employment Change|Unemployment Claims|Unemployment Rate|Average Hourly Earnings m/m|Core CPI m/m|CPI [my]/[my]|Core Retail Sales m/m|Retail Sales m/m|Core PPI m/m|PPI m/m|(Advance|Prelim|Final) GDP q/q|Core PCE Price Index m/m|Core Durable Goods Orders m/m|Trade Balance)$','NY','08:30'),
('USD',r'^ADP Non-Farm Employment Change$','NY','08:15'),('USD',r'^(ISM (Manufacturing|Services|Non-Manufacturing) PMI|CB Consumer Confidence|JOLTS Job Openings|New Home Sales|Existing Home Sales|Pending Home Sales m/m)$','NY','10:00'),
('USD',r'^(FOMC Statement|Federal Funds Rate|FOMC Meeting Minutes)$','NY','14:00'),('AUD',r'^(Employment Change|Unemployment Rate|CPI q/q|Retail Sales m/m)$','SY','11:30'),('AUD',r'^(Cash Rate|RBA Rate Statement)$','SY','14:30')]
fix=pd.Series(False,index=c.index)
for cur,pat,z,hm in R:
    m=c.dateonly&(c.Currency==cur)&E.str.match(pat.replace('(','(?:'))
    c.loc[m,'ts']=pd.to_datetime(c.date[m]+' '+hm).dt.tz_localize(Z[z]).dt.tz_convert('UTC').astype('datetime64[ns, UTC]');fix|=m
c['time_ok']=~c.dateonly|fix
fomc=(c.Currency=='USD')&E.isin(['FOMC Statement','Federal Funds Rate'])&c.dateonly&(c.date<'2013-03-01');c.loc[fomc,'time_ok']=False  # 12:30/14:15 mix then
print('usable time',c.time_ok.mean().round(3))
o=c[['ts','date','time_ok','Currency','Impact','Event','Actual','Forecast','Previous']].sort_values('ts');o[o.date<'2024-01-01'].to_parquet('research/calendar.parquet');o.to_parquet('SEALED/calendar.parquet')
h=pd.read_parquet('raw/usdjpy_fixed.parquet',columns=['high','low'])[:'2023'];r=(h.high/h.low-1);V=r.values;ix=r.index.as_unit('ns').asi8
for nm in('Non-Farm Employment Change','CPI m/m','Core Retail Sales m/m','FOMC Statement','ISM Services PMI','ISM Non-Manufacturing PMI'):
    e=o[(o.Currency=='USD')&(o.Event==nm)&o.time_ok&(o.date<'2024')];M=[];Y=[]
    for t in e.ts.dt.as_unit('ns').astype('int64'):
        g=t+np.arange(-90,91)*60_000_000_000;j=np.searchsorted(ix,g).clip(0,len(ix)-1);w=np.where(ix[j]==g,V[j],np.nan)
        if np.isfinite(w).sum()>100:M.append(w/np.nanmedian(w));Y.append(pd.Timestamp(t).year//4*4)
    M=np.array(M);Y=np.array(Y);print(nm,{int(y):(int(np.nanargmax(np.nanmedian(M[Y==y],0)))-90,round(float(np.nanmedian(M[Y==y],0)[90]),1),int((Y==y).sum())) for y in np.unique(Y)})
