import os
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_v]='1'
# SCHEMA-ONLY inventory: TAP_SCHEMA columns + global COUNT + TOP5 for transit-related
# gaiadr4 tables. No bulge cone/box row query is issued here (freeze precedes counts).
import io, time, datetime, json
import pandas as pd, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))
RAW=os.path.join(ROOT,'work/muse_gaiadr4exobulge/raw'); os.makedirs(RAW,exist_ok=True)
TAP='https://gea.esac.esa.int/tap-server/tap/sync'
HDR={'User-Agent':'sky-gaiadr4exobulge/1.0 public-data research read-only TAP'}
Q=chr(39)
def log(m):
    line='['+datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')+'] '+m
    print(line,flush=True)
    open(os.path.join(RAW,'inventory_log.txt'),'a').write(line+'\n')
def tap(name,adql,tries=3,timeout=120):
    open(os.path.join(RAW,name+'.adql.txt'),'w').write(adql+'\n')
    last='not attempted'
    for a in range(tries):
        try:
            r=requests.post(TAP,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',MAXREC='500000',QUERY=adql),headers=HDR,timeout=timeout)
            if r.status_code!=200 or r.text.lstrip().startswith('<'):
                last='HTTP %d head=%r'%(r.status_code,r.text[:250]); log(name+' attempt%d '%(a+1)+last); time.sleep(5*(a+1)); continue
            df=pd.read_csv(io.StringIO(r.text)); df.to_csv(os.path.join(RAW,name+'.csv'),index=False)
            log('%s OK n=%d cols=%s'%(name,len(df),','.join(map(str,df.columns)))); return df,'OK'
        except Exception as e:
            last='%s: %s'%(type(e).__name__,e); log(name+' attempt%d FAIL '%(a+1)+last); time.sleep(5*(a+1))
    log(name+' UNAVAILABLE after %d attempts :: %s'%(tries,last)); return None,'UNAVAILABLE: '+last
want=['gaiadr4.gaia_exoplanet_candidates','gaiadr4.vari_planetary_transit','gaiadr4.rvs_transit_description']
res={}
for t in want:
    s=t.split('.')[-1]; res[s]={}
    d,st=tap('schema_columns_'+s,'SELECT column_name, datatype, description FROM TAP_SCHEMA.columns WHERE table_name='+Q+t+Q+' ORDER BY column_name')
    res[s]['columns_status']=st
    if d is not None: res[s]['columns']=list(d.column_name.values)
    d,st=tap('count_'+s,'SELECT COUNT(*) AS n FROM '+t)
    res[s]['count_status']=st
    if d is not None and len(d): res[s]['count']=int(d.iloc[0,0])
    d,st=tap('top5_'+s,'SELECT TOP 5 * FROM '+t)
    res[s]['top5_status']=st
    if d is not None: res[s]['top5_columns']=list(d.columns)
json.dump(res,open(os.path.join(RAW,'inventory_summary.json'),'w'),indent=1,default=str)
log('INVENTORY DONE'); print(json.dumps(res,indent=1)[:8000])
