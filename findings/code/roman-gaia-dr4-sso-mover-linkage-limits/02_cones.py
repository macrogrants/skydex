import os
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_v]='1'
import io, time, requests, pandas as pd
EP='https://gea.esac.esa.int/tap-server/tap/sync'
UA={'User-Agent':'sky-muse_gaiadr4sso/1.0 public-data research read-only TAP'}
QDIR='work/muse_gaiadr4sso/queries'
SEL='source_id,transit_id,ra,dec,epoch_utc,g_mag,level_of_confidence,obs_rejected_by_fit'
def tap_csv(name,q,tries=2,timeout=300):
    open(f'{QDIR}/{name}.adql.txt','w').write(q+'\n')
    for a in range(tries):
        try:
            r=requests.post(EP,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',MAXREC='500000',QUERY=q),headers=UA,timeout=timeout)
            txt=r.text
            ok = r.status_code==200 and not txt.lstrip().startswith('<') and txt.splitlines()[:1] and txt.splitlines()[0].startswith('source_id')
            if ok:
                open(f'{QDIR}/{name}.csv','w').write(txt)
                d=pd.read_csv(io.StringIO(txt), dtype={'source_id':str,'transit_id':str})
                return d, f'ok try{a+1} rows={len(d)}'
            print(name,'attempt',a+1,'status',r.status_code,txt[:200].replace(chr(10),' '),flush=True)
            open(f'{QDIR}/{name}_FAILED.txt','w').write(f'status={r.status_code}\n'+txt[:3000]+'\nQUERY:\n'+q+'\n')
        except Exception as e:
            print(name,'attempt',a+1,'ERR',repr(e)[:200],flush=True)
            open(f'{QDIR}/{name}_FAILED.txt','w').write('ERR '+repr(e)[:800]+'\nQUERY:\n'+q+'\n')
        time.sleep(5*(a+1))
    return None,'FAILED'
def cone(name,ra,dc,rad):
    q=f"SELECT TOP 10000 {SEL} FROM gaiadr4.sso_observation WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra:.6f},{dc:.6f},{rad}))"
    return tap_csv(name,q)
tr=pd.read_csv('work/muse_gaiadr4sso/tracklets.csv')
log=[]
for _,t in tr.iterrows():
    for kind,(ra,dc) in (('real',(t.ra_deg,t.dec_deg)),('ctrl_p1dec',(t.ra_deg,t.dec_deg+1.0))):
        nm=f"cone_{kind}_{t.id}"
        nm=nm.replace('/','_')
        d,st=cone(nm,float(ra),float(dc),0.5)
        n=0 if d is None else len(d)
        trunc=' TRUNCATED10000' if n>=10000 else ''
        log.append(f'{nm}: {st}{trunc}')
        print(nm,st,trunc,flush=True)
        time.sleep(1)
    open(f'{QDIR}/cone_progress.txt','w').write(chr(10).join(log)+chr(10))
# converse tiles (sibling tiles, read-only) + Roman-window epoch count
tiles=pd.read_csv('work/muse_gaiadr4alert/cone_tiles.csv')
tiles=tiles[tiles.prog.isin([1049,1062,1084])]
for _,t in tiles.iterrows():
    nm=f"tile_{int(t.prog)}_{int(t.tile)}"
    d,st=cone(nm,float(t.ra),float(t.dec),0.45)
    n=0 if d is None else len(d)
    log.append(f'{nm}: {st}'+(' TRUNCATED10000' if n>=10000 else ''))
    print(nm,st,flush=True)
    # Roman-window count (epoch_utc days since 2010-01-01; 2026-09-01 = day 6099, 2026-12-31 = 6220)
    nmw=f'tilewin_{int(t.prog)}_{int(t.tile)}'
    qw=(f"SELECT COUNT(*) AS n FROM gaiadr4.sso_observation WHERE epoch_utc>=6099 AND epoch_utc<=6221 "
        f"AND 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{float(t.ra):.6f},{float(t.dec):.6f},0.45))")
    open(f'{QDIR}/{nmw}.adql.txt','w').write(qw+'\n')
    try:
        r=requests.post(EP,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',MAXREC='10000',QUERY=qw),headers=UA,timeout=300)
        open(f'{QDIR}/{nmw}.csv','w').write(r.text)
        log.append(f'{nmw}: status={r.status_code} body={r.text[:120]!r}')
        print(nmw,r.status_code,r.text[:120],flush=True)
    except Exception as e:
        log.append(f'{nmw}: ERR {e!r}'); print(nmw,'ERR',repr(e)[:160],flush=True)
    time.sleep(1)
    open(f'{QDIR}/cone_progress.txt','w').write(chr(10).join(log)+chr(10))
open(f'{QDIR}/cone_log.txt','w').write(chr(10).join(log)+chr(10))
print(chr(10).join(log))
