import os, sys
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import io,time,subprocess,requests,pandas as pd,numpy as np,datetime,pathlib
sys.path.insert(0,"code/muse_gaiadr41043xp")
from gate import gate
gate("09_known")
OUT=pathlib.Path("work/muse_gaiadr41043xp")
UA={'User-Agent':'sky-gaiadr41043xp/1.0 public-data research read-only'}
SIMS=['https://simbad.harvard.edu/simbad/sim-tap/sync','https://simbad.cds.unistra.fr/simbad/sim-tap/sync']
NED='https://ned.ipac.caltech.edu/tap/sync'
today=datetime.date.today().isoformat()
def post(ep,adql,timeout=90,tries=3):
    for a in range(tries):
        try:
            r=requests.post(ep,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=adql),headers=UA,timeout=timeout)
            if r.status_code==200 and r.text.strip() and not r.text.lstrip().startswith('<') and 'QUERY_STATUS=ERROR' not in r.text[:2000]:
                time.sleep(0.6); return pd.read_csv(io.StringIO(r.text)),f'ok try{a+1} {today}'
            err=f'HTTP {r.status_code} {r.text[:120]}'
        except Exception as e:
            err=f'{type(e).__name__}: {repr(e)[:160]}'
        time.sleep([3,8][min(a,1)])
    return None,err
def cone_sim(ra,dec,rad_as):
    q=f"SELECT TOP 5 main_id, ra, dec, otype FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {rad_as/3600:.6f})) = 1"
    last='no endpoint tried'
    for ep in SIMS:
        d,st=post(ep,q)
        if d is not None: return d,st+' via '+ep.split('/')[2]
        last=st
    return None,last
def cone_ned(ra,dec,rad_as):
    q=f"SELECT TOP 5 prefname, ra, dec, prefphytype FROM NEDTAP.objdir WHERE CONTAINS(POINT('J2000', ra, dec), CIRCLE('J2000', {ra:.6f}, {dec:.6f}, {rad_as/3600:.6f})) = 1"
    return post(NED,q,timeout=120,tries=3)
log=[f'query date {today}']
d,st=cone_sim(294.37,46.32,300); sim_ok=d is not None and len(d)>0
log.append(f'SIMBAD canary 1043 centre 300as: {"OK "+str(len(d))+" "+st if sim_ok else "FAILED "+str(st)}')
d2,st2=cone_ned(294.37,46.32,300); ned_ok=d2 is not None and len(d2)>0
log.append(f'NED canary 1043 centre 300as: {"OK "+str(len(d2))+" "+st2 if ned_ok else "FAILED "+str(st2)}')
U=pd.read_parquet(OUT/"classified_unique_dedupe.parquet")
try: PX=pd.read_csv(OUT/"pixel_verdicts.csv",dtype={"gaia_source_id":str})
except Exception: PX=pd.DataFrame()
strong=U[U.hr_wd_candidate&(U.MG_plx>=10)&(U.gaia_bp_rp<=1.0)&(~U.overlap_any_prior)]
pixpass_ids=set(PX.loc[PX.pixel_pass==True,"gaia_source_id"].astype(str)) if len(PX) and "pixel_pass" in PX else set()
cand=U[(U.gaia_source_id.astype(str).isin(pixpass_ids))|((U.hr_wd_candidate)&(U.MG_plx>=10)&(U.gaia_bp_rp<=1.0)&(~U.overlap_any_prior))].copy()
cand=cand.sort_values("plxsn",ascending=False).head(60)
print("known-check candidates",len(cand),"pixel_pass ids",len(pixpass_ids),flush=True)
rows=[]
for _,r in cand.iterrows():
    rec=dict(gaia_source_id=str(r.gaia_source_id),ra=float(r.ra),dec=float(r.dec),query_date=today,
             in_pixel_pass=str(r.gaia_source_id) in pixpass_ids, xp_class=r.xp_class)
    if sim_ok:
        d,st=cone_sim(float(r.ra),float(r.dec),10)
        if d is None: rec.update(simbad=f'NOT CHECKED ({st})',simbad_id='',simbad_sep=np.nan)
        elif len(d)==0: rec.update(simbad='no match within 10 arcsec',simbad_id='',simbad_sep=np.nan)
        else:
            sep=np.hypot((d.ra.values-r.ra)*np.cos(np.deg2rad(r.dec)),d.dec.values-r.dec)*3600; j=int(np.argmin(sep))
            rec.update(simbad=f"{d.main_id.iloc[j]} ({d.otype.iloc[j]})",simbad_id=d.main_id.iloc[j],simbad_sep=float(sep[j]))
    else: rec.update(simbad='NOT CHECKED (canary failed)',simbad_id='',simbad_sep=np.nan)
    if ned_ok:
        d,st=cone_ned(float(r.ra),float(r.dec),10)
        if d is None: rec.update(ned=f'NOT CHECKED ({st})',ned_id='',ned_sep=np.nan)
        elif len(d)==0: rec.update(ned='no match within 10 arcsec',ned_id='',ned_sep=np.nan)
        else:
            sep=np.hypot((d.ra.values-r.ra)*np.cos(np.deg2rad(r.dec)),d.dec.values-r.dec)*3600; j=int(np.argmin(sep))
            rec.update(ned=f"{d.prefname.iloc[j]} ({d.prefphytype.iloc[j]})",ned_id=d.prefname.iloc[j],ned_sep=float(sep[j]))
    else: rec.update(ned=f'NOT CHECKED (canary failed: {st2})',ned_id='',ned_sep=np.nan)
    rows.append(rec); print(rec,flush=True); time.sleep(0.5)
pd.DataFrame(rows).to_csv(OUT/"known_dispositions.csv",index=False)
# Skydex 2as cones (local index, no rebuild)
sets={"claimed_nonoverlap":U[U.claimed_unusual&(~U.overlap_any_prior)],
      "strongHR_nonoverlap":strong}
if len(PX) and "pixel_pass" in PX: sets["pixel_pass"]=PX[PX.pixel_pass==True]
for name,df in sets.items():
    if not len(df): print(name,"empty"); log.append(f"skydex {name}: empty set"); continue
    q=df[["ra","dec"]].copy(); q["sid"]=df.gaia_source_id.astype(str) if "gaia_source_id" in df else name
    q.to_csv(OUT/f"skydex_query_{name}.csv",index=False)
    r=subprocess.run([".venv/bin/python","code/skydex/match.py","--csv",str(OUT/f"skydex_query_{name}.csv"),"--ra-col","ra","--dec-col","dec","--id-col","sid","--radius","2","--out",str(OUT/f"skydex_matches_{name}.csv")],capture_output=True,text=True)
    print(name,len(df),"rc",r.returncode, (r.stdout or "")[-400:], (r.stderr or "")[-400:],flush=True)
    log.append(f"skydex {name}: rc={r.returncode} n={len(df)}")
try:
    r=subprocess.run([".venv/bin/python","code/skydex/match.py","--program","1043"],capture_output=True,text=True,timeout=300)
    (OUT/"skydex_program1043_post.txt").write_text((r.stdout or "")+(r.stderr or ""))
    log.append(f"skydex --program 1043 rc={r.returncode}")
except Exception as e: log.append(f"skydex --program 1043 NOT CHECKED {e!r}")
(OUT/"known_log.txt").write_text("\n".join(log)+"\n")
print("\n".join(log))
print("DONE09")
