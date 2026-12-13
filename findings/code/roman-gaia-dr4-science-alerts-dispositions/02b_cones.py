import os
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_v]='1'
import io,time,requests,pandas as pd
EP='https://gea.esac.esa.int/tap-server/tap/sync'; UA={'User-Agent':'sky-muse_gaiadr4alert/1.0 public-data research read-only TAP'}
QD='work/muse_gaiadr4alert/queries'
def tap(name,q,tries=5,timeout=240):
    open(f'{QD}/{name}.adql.txt','w').write(q+'\n')
    for a in range(tries):
        try:
            r=requests.post(EP,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',MAXREC='500000',QUERY=q),headers=UA,timeout=timeout)
            bad=('QUERY_STATUS" value="ERROR' in r.text[:2000]) or r.text.lstrip().startswith('<html')
            if r.status_code==200 and not bad and r.text.strip():
                open(f'{QD}/{name}.csv','w').write(r.text)
                return pd.read_csv(io.StringIO(r.text),dtype={'name':str,'source_id':str}),f'ok try{a+1}'
            print(name,'attempt',a+1,'status',r.status_code,'bad',bad,r.text[:200].replace(chr(10),' '),flush=True)
        except Exception as e: print(name,'attempt',a+1,'ERR',repr(e)[:160],flush=True)
        time.sleep(5*(a+1))
    open(f'{QD}/{name}_FAILED.txt','w').write('FAILED after retries\n'+q+'\n')
    return None,'FAILED'
tiles=pd.read_csv('work/muse_gaiadr4alert/cone_tiles.csv')
tiles=tiles[~((tiles.prog==1018)&(tiles.ra>100))].reset_index(drop=True)
SEL="a.name,a.source_id,a.transit_id,g.ra,g.dec,g.ref_epoch,g.pmra,g.pmdec,g.parallax,g.phot_g_mean_mag"
def cone_q(ra,dc,rad): return f"SELECT TOP 5000 {SEL} FROM gaiadr4.science_alerts AS a JOIN gaiadr4.gaia_source AS g ON a.source_id=g.source_id WHERE 1=CONTAINS(POINT('ICRS',g.ra,g.dec),CIRCLE('ICRS',{ra:.6f},{dc:.6f},{rad}))"
allrows=[]; log=[]
for _,t in tiles.iterrows():
    for kind,(ra,dc) in (('real',(t.ra,t.dec)),('shift_p05dec',(t.ra,t.dec+0.5))):
        nm=f"cone_{kind}_{int(t.prog)}_{int(t.tile)}"
        dd,st=tap(nm,cone_q(float(ra),float(dc),float(t.rad_deg)))
        n=0 if dd is None else len(dd); log.append(f'{nm}: {st} rows={n}'); print(nm,st,n,flush=True)
        if dd is not None and n:
            dd=dd.copy(); dd['prog']=int(t.prog); dd['tile']=int(t.tile); dd['kind']=kind; dd['tile_ra']=t.ra; dd['tile_dec']=t.dec; allrows.append(dd)
        time.sleep(1)
open(f'{QD}/cone_log_b.txt','w').write(chr(10).join(log)+chr(10))
out=pd.concat(allrows,ignore_index=True) if allrows else pd.DataFrame(columns=['name','source_id','prog','tile','kind'])
out.to_csv('work/muse_gaiadr4alert/alerts_cones_raw.csv',index=False)
print('raw rows',len(out)); print(chr(10).join(log))
if len(out): print(out[out.kind==chr(114)+'eal'].to_string())
