#!/usr/bin/env python
"""Gaia DR4 (read-only M13 cone caches) + SIMBAD + Skydex + PR636 dedupe for pixel-vetted finalists."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys, json, time, io, subprocess
import numpy as np, pandas as pd, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
OUT=os.path.join(ROOT,"work/muse_m13flare/results"); t0=time.time(); Q=chr(39)
pix=pd.read_csv(os.path.join(OUT,"pixel_check.csv"))
pix=pix.reset_index(drop=True); pix["rank"]=np.arange(len(pix))
print("catalogue pool (pixel-vetted)",len(pix),flush=True)
# Gaia DR4 caches (read-only, muse_gaiadr4m13)
gaia=None; vari=None; gnote=""
try:
    gaia=pd.read_csv(os.path.join(ROOT,"work/muse_gaiadr4m13/raw/gaia_source_m13.csv"),dtype={"source_id":str})
    vari=pd.read_csv(os.path.join(ROOT,"work/muse_gaiadr4m13/raw/vari_summary_m13.csv"),dtype={"source_id":str})
    gnote=f"gaia_source rows={len(gaia)} vari_summary rows={len(vari)} (r<=0.75deg of M13 centre cache)"
    print(gnote,flush=True)
except Exception as e:
    gnote=f"FAILED {repr(e)[:200]}"; print("GAIA cache FAIL",gnote,flush=True)
INFLAGS=[c for c in (vari.columns if vari is not None else []) if c.startswith("in_vari_")]
varmap={}
if vari is not None and len(vari):
    for _,r in vari.iterrows():
        fl=[c for c in INFLAGS if str(r[c]).lower() in ("true","t","1")]
        varmap[str(r["source_id"])]=fl
def gaia_match(ra,dec):
    if gaia is None: return ("NOT_CHECKED","",np.nan,"")
    gra=gaia.ra.values.astype(float).copy(); gdec=gaia.dec.values.astype(float).copy()
    try:
        ref=gaia.ref_epoch.values.astype(float); dt=2026.8-ref
        gra=gra+(np.nan_to_num(gaia.pmra.values.astype(float))*dt)/3.6e6/np.maximum(np.cos(np.radians(gdec)),0.2)
        gdec=gdec+(np.nan_to_num(gaia.pmdec.values.astype(float))*dt)/3.6e6
    except Exception: pass
    sep=np.nan_to_num(np.hypot((gra-ra)*np.cos(np.radians(dec)),gdec-dec)*3600.0, nan=1e9)
    j=int(np.argmin(sep)); sid=str(gaia.source_id.values[j])
    dcen=float(np.hypot((ra-250.4218)*np.cos(np.radians(36.4599)),dec-36.4599))
    if sep[j]<=2.0:
        fl=varmap.get(sid,[])
        return ("DR4_VARI_MATCH" if fl else "NO_DR4_VARI",";".join(fl),float(sep[j]),sid)
    return ("NO_DR4_COUNTERPART" if dcen<=0.75 else "NOT_CHECKED_outside_cache_r0.75deg","",float(sep[j]),"")
# Skydex
qdf=pix[["rank","ra","dec"]].copy(); qdf.to_csv(os.path.join(OUT,"skydex_query.csv"),index=False)
sk={}
if len(pix):
    cp=subprocess.run([".venv/bin/python","code/skydex/match.py","--csv",os.path.join(OUT,"skydex_query.csv"),"--ra-col","ra","--dec-col","dec","--id-col","rank","--radius","5","--out",os.path.join(OUT,"skydex_matches.csv")],cwd=ROOT,capture_output=True,text=True,timeout=900)
    print("skydex rc",cp.returncode,cp.stdout[-500:],cp.stderr[-300:],flush=True)
    if os.path.exists(os.path.join(OUT,"skydex_matches.csv")):
        SM=pd.read_csv(os.path.join(OUT,"skydex_matches.csv"))
        if len(SM):
            SM=SM.sort_values("sep_arcsec")
            for _,r in SM.iterrows():
                try: ii=int(float(r["query"]))
                except Exception: continue
                if ii not in sk: sk[ii]=(float(r.sep_arcsec),str(r.finding_id))
# SIMBAD canary + cones
STAP="https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"; SH={"User-Agent":"sky-m13flare/1.0 public-data research read-only TAP"}
def stap(q,tries=3):
    err=None
    for a in range(tries):
        try:
            resp=requests.post(STAP,data={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":q},headers=SH,timeout=90); resp.raise_for_status(); return resp.text
        except Exception as e: err=e; time.sleep(2*(a+1))
    raise err
def scone(ra,dec,rad=5.0):
    q=f"SELECT TOP 5 main_id, otype, ra, dec FROM basic WHERE CONTAINS(POINT({Q}ICRS{Q}, ra, dec), CIRCLE({Q}ICRS{Q}, {ra:.6f}, {dec:.6f}, {rad/3600:.6f})) = 1"
    return stap(q)
simbad_ok=False; scan_txt=""
try:
    ct=scone(279.23473479,38.78368896,30.0); scan_txt=f"vega_rows={len(ct.strip().splitlines())-1}"; simbad_ok=len(ct.strip().splitlines())>1
    print("simbad canary",scan_txt,flush=True)
except Exception as e:
    scan_txt=f"FAILED {repr(e)[:250]}"; print("simbad canary FAIL",scan_txt,flush=True)
open(os.path.join(OUT,"simbad_canary.txt"),"w").write(scan_txt+"\n")
open(os.path.join(OUT,"gaia_canary.txt"),"w").write(gnote+" (cache cone, no live query)\n")
# PR636 dedupe
pr636=[]
try:
    P=pd.read_csv(os.path.join(ROOT,"work/flare/results_v2/flare_catalogue.csv"))
    for _,r in P.iterrows():
        if str(r.get("ds",""))=="m13": pr636.append((float(r.ra),float(r.dec),float(r.t_peak_mjd),str(r.get("name",""))))
    print("PR636 m13 rows",len(pr636),flush=True)
except Exception as e: print("PR636 load FAIL",repr(e)[:200],flush=True)
rows=[]
for _,r in pix.iterrows():
    rank=int(r["rank"]); ra=float(r.ra); dec=float(r.dec)
    gm,gflags,gsep,gsid=gaia_match(ra,dec)
    sm_id=""; sm_ot=""; sm_stat="NOT_CHECKED"
    if simbad_ok:
        try:
            txt=scone(ra,dec,5.0); df=pd.read_csv(io.StringIO(txt))
            if len(df): sm_id=str(df.main_id.iloc[0]); sm_ot=str(df.otype.iloc[0]); sm_stat="HIT"
            else: sm_stat="NO_HIT"
        except Exception as e: sm_stat=f"NOT_CHECKED {type(e).__name__}"
    hit=sk.get(rank,(np.nan,""))
    dd=""
    tpeak=float(r.get("mjd_j",np.nan)) if "mjd_j" in pix.columns else np.nan
    for pra,pdec,ptm,pnm in pr636:
        sep=float(np.hypot((ra-pra)*np.cos(np.radians(dec)),dec-pdec)*3600)
        if sep<=2.0 and np.isfinite(tpeak) and abs(tpeak-ptm)<=0.05: dd=f"PR636:{pnm}"
    is_unknown = bool(r.get("pixel_pass",False)) and str(r.get("lat_status",""))=="ok" and gm in ("NO_DR4_VARI","NO_DR4_COUNTERPART") and sm_stat=="NO_HIT" and hit[1]=="" and dd==""
    rows.append(dict(rank=rank,sid=int(r.sid),det=r.det,date=int(r.date),ra=ra,dec=dec,run_len=int(r.run_len),
        gaia=gm,gaia_flags=gflags,gaia_sep=gsep,gaia_source_id=gsid,
        simbad=sm_stat,simbad_id=sm_id,simbad_otype=sm_ot,skydex_sep=hit[0],skydex_id=hit[1],dedupe_pr636=dd,
        pixel_pass=bool(r.get("pixel_pass",False)),lat_status=str(r.get("lat_status","")),fail_reasons=str(r.get("fail_reasons","")),
        unknown=is_unknown))
D=pd.DataFrame(rows); D.to_csv(os.path.join(OUT,"dispositions.csv"),index=False)
unk=D[D.unknown==True] if len(D) else D
unk.to_csv(os.path.join(OUT,"unknown.csv"),index=False)
print(D.to_string(),flush=True); print("UNKNOWN",len(unk),flush=True)
json.dump(dict(gaia_note=gnote,simbad_canary=scan_txt,n_unknown=int(len(unk)),elapsed_s=float(time.time()-t0)),open(os.path.join(OUT,"disposition_counts.json"),"w"),indent=1)
print("04 DONE",round(time.time()-t0,1),flush=True)
