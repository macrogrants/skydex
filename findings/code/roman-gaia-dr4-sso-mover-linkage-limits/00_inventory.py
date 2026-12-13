import os
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_v]='1'
import io, time, requests, pandas as pd
EP='https://gea.esac.esa.int/tap-server/tap/sync'
UA={'User-Agent':'sky-muse_gaiadr4sso/1.0 public-data research read-only TAP'}
QDIR='work/muse_gaiadr4sso/queries'
os.makedirs(QDIR, exist_ok=True)
def tap(name,q,tries=2,timeout=180):
    open(f'{QDIR}/{name}.adql.txt','w').write(q+'\n')
    for a in range(tries):
        try:
            r=requests.post(EP,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',MAXREC='500000',QUERY=q),headers=UA,timeout=timeout)
            txt=r.text
            if r.status_code==200 and not txt.lstrip().startswith('<') and 'ERROR' not in txt[:300].upper():
                open(f'{QDIR}/{name}.csv','w').write(txt)
                try: d=pd.read_csv(io.StringIO(txt), dtype={'source_id':str,'transit_id':str,'solution_id':str})
                except Exception: d=pd.DataFrame()
                return d, f'ok try{a+1} rows={len(d)}'
            print(name,'attempt',a+1,'status',r.status_code,txt[:200].replace(chr(10),' '),flush=True)
            open(f'{QDIR}/{name}_FAILED.txt','w').write(f'status={r.status_code}\n'+txt[:2000]+'\nQUERY:\n'+q+'\n')
        except Exception as e:
            print(name,'attempt',a+1,'ERR',repr(e)[:200],flush=True)
            open(f'{QDIR}/{name}_FAILED.txt','w').write('ERR '+repr(e)[:500]+'\nQUERY:\n'+q+'\n')
        time.sleep(5*(a+1))
    return None,'FAILED'
log=[]
queries=[
 ('tables_sso',"SELECT table_name,schema_name FROM TAP_SCHEMA.tables WHERE table_name LIKE '%sso%' ORDER BY table_name"),
 ('schema_sso_observation',"SELECT column_name,datatype,description FROM TAP_SCHEMA.columns WHERE table_name='gaiadr4.sso_observation' ORDER BY column_name"),
 ('schema_sso_source',"SELECT column_name,datatype,description FROM TAP_SCHEMA.columns WHERE table_name='gaiadr4.sso_source' ORDER BY column_name"),
 ('schema_sso_alerts',"SELECT column_name,datatype,description FROM TAP_SCHEMA.columns WHERE table_name='gaiadr4.sso_alerts' ORDER BY column_name"),
 ('schema_onboard_sso_af_detection',"SELECT column_name,datatype,description FROM TAP_SCHEMA.columns WHERE table_name='gaiadr4.onboard_sso_af_detection' ORDER BY column_name"),
 ('count_sso_source',"SELECT COUNT(*) AS n FROM gaiadr4.sso_source"),
 ('count_sso_observation',"SELECT COUNT(*) AS n FROM gaiadr4.sso_observation"),
 ('sso_obs_epoch_max',"SELECT TOP 3 source_id,transit_id,ra,dec,epoch_utc,g_mag FROM gaiadr4.sso_observation ORDER BY epoch_utc DESC"),
 ('sso_obs_epoch_min',"SELECT TOP 3 source_id,transit_id,ra,dec,epoch_utc,g_mag FROM gaiadr4.sso_observation ORDER BY epoch_utc ASC"),
 ('canary_sso_cone',"SELECT TOP 5 source_id,transit_id,ra,dec,epoch_utc,g_mag FROM gaiadr4.sso_observation WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',150.119165,2.204808,0.1))"),
]
for name,q in queries:
    d,st=tap(name,q)
    log.append(f'{name}: {st}')
    print(name,st,flush=True)
    if d is not None and len(d): print(d.head(8).to_string(),flush=True)
    time.sleep(1)
open(f'{QDIR}/inventory_log.txt','w').write(chr(10).join(log)+chr(10))
print(chr(10).join(log))
