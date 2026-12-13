import os
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_v]='1'
import io,time,requests,pandas as pd
EP='https://gea.esac.esa.int/tap-server/tap/sync'
UA={'User-Agent':'sky-muse_gaiadr4alert/1.0 public-data research read-only TAP'}
OUT='work/muse_gaiadr4alert/queries'; os.makedirs(OUT,exist_ok=True)
def tap(name,q,tries=6):
    open(f'{OUT}/{name}.adql.txt','w').write(q+'\n')
    for a in range(tries):
        try:
            r=requests.post(EP,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',MAXREC='500000',QUERY=q),headers=UA,timeout=150)
            if r.status_code==200 and not r.text.lstrip().startswith('<') and 'ERROR' not in r.text[:300].upper():
                open(f'{OUT}/{name}.csv','w').write(r.text)
                return pd.read_csv(io.StringIO(r.text)),f'ok try{a+1}'
            print(name,'attempt',a+1,'status',r.status_code,r.text[:250].replace(chr(10),' '),flush=True)
        except Exception as e:
            print(name,'attempt',a+1,'ERR',repr(e)[:200],flush=True)
        time.sleep(4*(a+1))
    return None,'FAILED after retries (recorded, not fabricated)'
log=[]
qs={
 'tap_schema_tables_gaiadr4': "SELECT table_name,schema_name FROM TAP_SCHEMA.tables WHERE schema_name='gaiadr4' ORDER BY table_name",
 'tap_schema_science_alerts_cols': "SELECT column_name,datatype,description FROM TAP_SCHEMA.columns WHERE table_name='gaiadr4.science_alerts' ORDER BY column_name",
 'tap_schema_mixedin_cols': "SELECT column_name,datatype,description FROM TAP_SCHEMA.columns WHERE table_name='gaiadr4.alerts_mixedin_sourceids' ORDER BY column_name",
 'tap_schema_sso_alerts_cols': "SELECT column_name,datatype,description FROM TAP_SCHEMA.columns WHERE table_name='gaiadr4.sso_alerts' ORDER BY column_name",
 'count_science_alerts': "SELECT COUNT(*) AS n FROM gaiadr4.science_alerts",
 'count_mixedin': "SELECT COUNT(*) AS n FROM gaiadr4.alerts_mixedin_sourceids",
 'count_sso_alerts': "SELECT COUNT(*) AS n FROM gaiadr4.sso_alerts",
}
for n,q in qs.items():
    d,st=tap(n,q); log.append(f'{n}: {st} rows={0 if d is None else len(d)}')
    if d is not None and len(d)<=200: print(d.to_string())
open(f'{OUT}/inventory_log.txt','w').write(chr(10).join(log)+chr(10))
print(chr(10).join(log))
