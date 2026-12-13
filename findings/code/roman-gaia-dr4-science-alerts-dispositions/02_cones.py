import os
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_v]='1'
import io,time,requests,pandas as pd
EP='https://gea.esac.esa.int/tap-server/tap/sync'
UA={'User-Agent':'sky-muse_gaiadr4alert/1.0 public-data research read-only TAP'}
QDIR='work/muse_gaiadr4alert/queries'
def tap(name,q,tries=4,timeout=240):
    open(f'{QDIR}/{name}.adql.txt','w').write(q+'\n')
    for a in range(tries):
        try:
            r=requests.post(EP,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',MAXREC='500000',QUERY=q),headers=UA,timeout=timeout)
            if r.status_code==200 and not r.text.lstrip().startswith('<') and 'ERROR' not in r.text[:300].upper():
                open(f'{QDIR}/{name}.csv','w').write(r.text)
                return pd.read_csv(io.StringIO(r.text),dtype={'name':str,'source_id':str,'alert_id':str}),f'ok try{a+1}'
            print(name,'attempt',a+1,'status',r.status_code,r.text[:200].replace(chr(10),' '),flush=True)
        except Exception as e:
            print(name,'attempt',a+1,'ERR',repr(e)[:160],flush=True)
        time.sleep(5*(a+1))
    open(f'{QDIR}/{name}_FAILED.txt','w').write('FAILED after retries\n'+q+'\n')
    return None,'FAILED'
log=[]
def schema(name,table):
    d,st=tap(name,f"SELECT column_name,datatype,description FROM TAP_SCHEMA.columns WHERE table_name='{table}' ORDER BY column_name")
    log.append(f'{name}: {st} rows={0 if d is None else len(d)}')
    print(name,st, list(d.column_name) if d is not None else None,flush=True)
    return d
d_sso=schema('tap_schema_sso_observation_cols','gaiadr4.sso_observation')
d_asp=schema('tap_schema_all_source_photometry_cols','gaiadr4.all_source_photometry')
# canaries: (1) join works without cone; (2) gaia_source cone works
d,st=tap('canary_join_top5',"SELECT TOP 5 a.name,a.source_id,a.transit_id,g.ra,g.dec,g.phot_g_mean_mag FROM gaiadr4.science_alerts AS a JOIN gaiadr4.gaia_source AS g ON a.source_id=g.source_id")
log.append(f'canary_join_top5: {st} rows={0 if d is None else len(d)}'); print('canary_join',st,flush=True)
if d is not None: print(d.to_string(),flush=True)
d2,st2=tap('canary_sirius_cone',"SELECT TOP 5 source_id,ra,dec,phot_g_mean_mag FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',101.287,-16.716,0.1))",timeout=120)
log.append(f'canary_sirius_cone: {st2} rows={0 if d2 is None else len(d2)}')
if d is None or len(d)==0: log.append('CANARY JOIN FAILED - STOP before cones')
open(f'{QDIR}/cone_log.txt','w').write(chr(10).join(log)+chr(10))
if d is None or len(d)==0:
    print('STOP canary failed'); raise SystemExit(2)
tiles=pd.read_csv('work/muse_gaiadr4alert/cone_tiles.csv')
tiles=tiles[~((tiles.prog==1018)&(tiles.ra>100))].reset_index(drop=True)
print('tiles used',len(tiles),flush=True)
SEL="a.name,a.source_id,a.transit_id,g.ra,g.dec,g.ref_epoch,g.pmra,g.pmdec,g.parallax,g.phot_g_mean_mag,g.phot_g_mean_flux_over_error"
def cone_q(ra,dc,rad): return f"SELECT TOP 5000 {SEL} FROM gaiadr4.science_alerts AS a JOIN gaiadr4.gaia_source AS g ON a.source_id=g.source_id WHERE 1=CONTAINS(POINT('ICRS',g.ra,g.dec),CIRCLE('ICRS',{ra:.6f},{dc:.6f},{rad}))"
allrows=[]; log2=[]
for _,t in tiles.iterrows():
    for kind,(ra,dc) in (('real',(t.ra,t.dec)),('shift_p05dec',(t.ra,t.dec+0.5))):
        nm=f"cone_{kind}_{int(t.prog)}_{int(t.tile)}"
        dd,st=tap(nm,cone_q(float(ra),float(dc),float(t.rad_deg)))
        n=0 if dd is None else len(dd)
        log2.append(f'{nm}: {st} rows={n}')
        print(nm,st,n,flush=True)
        if dd is not None and n:
            dd=dd.copy(); dd['prog']=int(t.prog); dd['tile']=int(t.tile); dd['kind']=kind; dd['tile_ra']=t.ra; dd['tile_dec']=t.dec; allrows.append(dd)
        time.sleep(1)
open(f'{QDIR}/cone_log.txt','a').write(chr(10).join(log2)+chr(10))
out=pd.concat(allrows,ignore_index=True) if allrows else pd.DataFrame()
out.to_csv('work/muse_gaiadr4alert/alerts_cones_raw.csv',index=False)
print('raw rows',len(out),flush=True)
# SSO cones via sso_observation if ra/dec present
sso_done='not attempted'
if d_sso is not None and {'ra','dec','transit_id'} <= set(d_sso.column_name):
    srows=[]; slog=[]
    for _,t in tiles.iterrows():
        nm=f"sso_cone_real_{int(t.prog)}_{int(t.tile)}"
        q=f"SELECT TOP 5000 o.transit_id,o.ra,o.dec FROM gaiadr4.sso_observation AS o WHERE 1=CONTAINS(POINT('ICRS',o.ra,o.dec),CIRCLE('ICRS',{t.ra:.6f},{t.dec:.6f},{t.rad_deg}))"
        dd,st=tap(nm,q,tries=2,timeout=180); n=0 if dd is None else len(dd)
        slog.append(f'{nm}: {st} rows={n}'); print(nm,st,n,flush=True)
        if dd is not None and n:
            dd=dd.copy(); dd['prog']=int(t.prog); dd['tile']=int(t.tile); srows.append(dd)
        time.sleep(1)
    pd.concat(srows,ignore_index=True).to_csv('work/muse_gaiadr4alert/sso_cones_raw.csv',index=False) if srows else None
    sso_done=f"done tiles={len(tiles)} rows={sum(len(x) for x in srows)}"
    open(f'{QDIR}/sso_cone_log.txt','w').write(chr(10).join(slog)+chr(10))
else:
    sso_done='skipped: sso_observation lacks ra/dec/transit_id columns (see schema csv)'
open(f'{QDIR}/cone_log.txt','a').write('SSO: '+sso_done+chr(10))
print('SSO',sso_done,flush=True)
print(chr(10).join(log2),flush=True)
