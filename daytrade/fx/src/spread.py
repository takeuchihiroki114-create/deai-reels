import pandas as pd,glob,json
o={}
for p in 'usd_jpy eur_usd gbp_usd eur_jpy gbp_jpy aud_jpy aud_usd chf_jpy nzd_usd'.split():
    s=pd.concat([pd.read_parquet(f,columns=['spr']) for f in sorted(glob.glob(f'SEALED/tick1m/{p}_2024_*.parquet'))]);i=s.index.tz_localize('UTC') if s.index.tz is None else s.index
    h=i.tz_convert('America/New_York').hour;pip=.01 if 'jpy' in p else .0001;o[p.replace('_','')]=(s.spr.groupby(h).median()/pip).round(2).tolist()
json.dump(o,open('src/spread_pips_by_ny_hour.json','w'));[print(k,'ny03',v[3],'ny08',v[8],'ny17',v[17],'ny20',v[20]) for k,v in o.items()]
