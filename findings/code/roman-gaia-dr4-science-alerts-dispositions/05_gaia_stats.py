import os
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_v]='1'
import io,time,requests,pandas as pd
EP='https://gea.esac.esa.int/tap-server/tap/sync'; UA={'User-Agent':'sky-muse_gaiadr4alert/1.0 public-data research read-only TAP'}
W='work/muse_gaiadr4alert'; QD=f'{W}/queries'
def tap(name,q,tries=5):
    open(f'{QD}/{name}.adql.txt','w').write(q+'\n')
    for a in range(tries):
        try:
            r=requests.post(EP,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',MAXREC='500000',QUERY=q),headers=UA,timeout=180)
            if r.status_code==200 and not r.text.lstrip().startswith('<') and 'ERROR' not in r.text[:300].upper():
                open(f'{QD}/{name}.csv','w').write(r.text); return pd.read_csv(io.StringIO(r.text),dtype={'source_id':str}),f'ok try{a+1}'
            print(name,a+1,r.status_code,r.text[:200].replace(chr(10),' '),flush=True)
        except Exception as e: print(name,a+1,repr(e)[:160],flush=True)
        time.sleep(5*(a+1))
    return None,'FAILED'
A=pd.read_csv(f'{W}/alerts_real.csv',dtype={'source_id':str})
log=[]
if len(A):
    ids=','.join(A.source_id.astype(str))
    q=f"SELECT source_id,phot_g_mean_mag,phot_g_flux_min,phot_g_flux_max,phot_g_flux_median,phot_g_n_obs,phot_bp_mean_mag,phot_rp_mean_mag FROM gaiadr4.all_source_photometry WHERE source_id IN ({ids})"
    d,st=tap('alerts_all_source_photometry',q); log.append(f'all_source_photometry: {st} rows={0 if d is None else len(d)}')
    q2=f"SELECT alert_source_id,mixed_in_source_id FROM gaiadr4.alerts_mixedin_sourceids WHERE alert_source_id IN ({ids})"
    d2,st2=tap('alerts_mixedin_lookup',q2); log.append(f'mixedin: {st2} rows={0 if d2 is None else len(d2)}')
else:
    log.append('no real alerts: skipped (recorded)')
open(f'{QD}/gaia_stats_log.txt','w').write(chr(10).join(log)+chr(10)); print(chr(10).join(log))
