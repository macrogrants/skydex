import os
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_v]='1'
# Controls first (RULES s1). If any control fails after retries: stop, mark NOT CHECKED.
# Then: vari_planetary_transit ALL rows joined to gaia_source (global, cached);
# exo bulge-box cross-check joined query (cached). Sequential TAP only.
import io, time, datetime, json, sys
import pandas as pd, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..')); RAW=os.path.join(ROOT,'work/muse_gaiadr4exobulge/raw'); os.makedirs(RAW,exist_ok=True)
TAP='https://gea.esac.esa.int/tap-server/tap/sync'
HDR={'User-Agent':'sky-gaiadr4exobulge/1.0 public-data research read-only TAP'}
def log(m):
    line='['+datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')+'] '+m
    print(line,flush=True); open(os.path.join(RAW,'fetch_log.txt'),'a').write(line+'\n')
def tap(name,adql,tries=3,timeout=120):
    open(os.path.join(RAW,name+'.adql.txt'),'w').write(adql+'\n'); last='not attempted'
    for a in range(tries):
        try:
            r=requests.post(TAP,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',MAXREC='500000',QUERY=adql),headers=HDR,timeout=timeout)
            if r.status_code!=200 or r.text.lstrip().startswith('<'):
                last='HTTP %d head=%r'%(r.status_code,r.text[:250]); log(name+' attempt%d '%(a+1)+last); time.sleep(5*(a+1)); continue
            df=pd.read_csv(io.StringIO(r.text),dtype={'source_id':str}); df.to_csv(os.path.join(RAW,name+'.csv'),index=False)
            log('%s OK n=%d cols=%s'%(name,len(df),','.join(map(str,df.columns)))); return df,'OK'
        except Exception as e:
            last='%s: %s'%(type(e).__name__,e); log(name+' attempt%d FAIL '%(a+1)+last); time.sleep(5*(a+1))
    log(name+' UNAVAILABLE :: '+last); return None,'UNAVAILABLE: '+last
res={}
# C1 vari TOP1 roundtrip
d,st=tap('ctrl_vari_top1_join',"SELECT TOP 1 v.source_id,v.solution_id,v.transit_period,g.ra,g.dec,g.ref_epoch FROM gaiadr4.vari_planetary_transit v JOIN gaiadr4.gaia_source g ON v.source_id=g.source_id")
res['C1_vari_top1']={'status':st,'n':0 if d is None else len(d),'pass':bool(d is not None and len(d)==1)}
# C2 exo TOP1 by-id join (expect gaia4nss sid 5375875638010549376, not required literally)
d,st=tap('ctrl_exo_top1_join',"SELECT TOP 1 e.source_id,e.gaia_candidate_id,g.ra,g.dec,g.ref_epoch FROM gaiadr4.gaia_exoplanet_candidates e JOIN gaiadr4.gaia_source g ON e.source_id=g.source_id")
res['C2_exo_top1']={'status':st,'n':0 if d is None else len(d),'pass':bool(d is not None and len(d)==1)}
if d is not None and len(d): res['C2_exo_top1']['source_id']=str(d.iloc[0].source_id)
# C3 bulge cone canary
d,st=tap('ctrl_bulge_cone',"SELECT TOP 20 source_id,ra,dec FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',267.5,-29.3,0.1))")
res['C3_bulge_cone']={'status':st,'n':0 if d is None else len(d),'pass':bool(d is not None and len(d)>0)}
json.dump(res,open(os.path.join(RAW,'controls_summary.json'),'w'),indent=1)
print(json.dumps(res,indent=1),flush=True)
if not all(v['pass'] for v in res.values()):
    log('CONTROL FAIL -> DR4 branch NOT CHECKED; stop before fetch'); sys.exit(2)
log('ALL CONTROLS PASS; fetching global vari join')
d,st=tap('vari_joined_all',"SELECT v.solution_id,v.source_id,v.transit_reference_time,v.transit_period,v.transit_depth,v.transit_duration,v.num_in_transit,g.ra,g.dec,g.pmra,g.pmdec,g.ref_epoch,g.parallax,g.parallax_error,g.phot_g_mean_mag,g.bp_rp,g.phot_bp_mean_mag,g.phot_rp_mean_mag,g.ruwe FROM gaiadr4.vari_planetary_transit v JOIN gaiadr4.gaia_source g ON v.source_id=g.source_id")
res['vari_joined_all']={'status':st,'n':0 if d is None else len(d)}
log('fetch exo bulge box cross-check (timeout 180)')
d2,st2=tap('exo_box_bulge_crosscheck',"SELECT e.source_id,e.gaia_candidate_id,e.gaia_confirmed_id,e.known_system,e.origin,e.solution_type,e.comments,g.ra,g.dec,g.pmra,g.pmdec,g.ref_epoch,g.parallax,g.parallax_error,g.phot_g_mean_mag,g.bp_rp,g.phot_bp_mean_mag,g.phot_rp_mean_mag,g.ruwe FROM gaiadr4.gaia_exoplanet_candidates e JOIN gaiadr4.gaia_source g ON e.source_id=g.source_id WHERE g.ra BETWEEN 264.3 AND 269.6 AND g.dec BETWEEN -31.6 AND -26.8",timeout=180)
res['exo_box_crosscheck']={'status':st2,'n':0 if d2 is None else len(d2)}
json.dump(res,open(os.path.join(RAW,'fetch_summary.json'),'w'),indent=1)
log('FETCH DONE '+json.dumps(res)); print(json.dumps(res,indent=1))
