import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys,json,time,io,subprocess
import numpy as np,pandas as pd,requests
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import lslib
ROOT=os.getcwd(); OUT=os.path.join(ROOT,"work/muse_1061varnative/results"); t0=time.time(); Q=chr(39)
R=pd.read_csv(os.path.join(OUT,"ls_results.csv")); V=pd.read_csv(os.path.join(OUT,"scramble_vet.csv")) if os.path.exists(os.path.join(OUT,"scramble_vet.csv")) else pd.DataFrame(columns=["idx","tier"])
P=pd.read_parquet(os.path.join(OUT,"lightcurves.parquet"))
pass_idx=sorted(V[V.tier=="PASS"].idx.astype(int).tolist()) if len(V) else []
pool=R[(~R.idx.isin(pass_idx))].sort_values("dchi2",ascending=False).head(100)
sel_idx=sorted(set(pass_idx+pool.idx.astype(int).tolist()))
print("PASS",len(pass_idx),"near",len(pool),"sel",len(sel_idx),flush=True)
# alias families + top5
groups={}
for idx,g in P.sort_values(["idx","t"]).groupby("idx"): groups[int(idx)]=(g.t.values.astype(float),g.mag_corr.values.astype(float),1/g.sigma.values.astype(float)**2,g.filt.values.astype(str))
info={}
for idx in sel_idx:
    r=R[R.idx==idx].iloc[0]; t,y,w,fl=groups[idx]
    pw,imp,aa,bb,chi0=lslib.spectrum(t,y,w,fl); peaks=lslib.top_peaks(pw,lslib.FREQS)
    span=float(r.span); meds=[np.median(t[fl==f]) for f in ("F213","F062","F158") if (fl==f).any()]; dtb=float(np.median(np.diff(sorted(meds)))) if len(meds)>1 else span
    fam=set()
    for kk in range(-3,4):
        for base in (span,dtb):
            f=float(r.f_best+kk/max(base,1e-9))
            if 3.0<=f<=80.0: fam.add(round(1.0/f,5))
    wspans=[float(t[fl==f].max()-t[fl==f].min()) for f in np.unique(fl)]
    info[idx]=dict(top5=";".join("%.5f d f=%.3f p=%.3f"%(p,f,pw_) for f,p,pw_ in peaks),alias_periods=";".join(str(x) for x in sorted(fam)),alias_flag="PARTIALLY_RESOLVED" if max(wspans)>=0.25*float(r.P_best) else "ALIAS_FAMILY",dtblock=dtb)
# Gaia DR4 vari cone + canary
TAP="https://gea.esac.esa.int/tap-server/tap/sync"; HDR={"User-Agent":"sky-1061varnative/1.0 public-data research read-only TAP"}
def tap(adql,tries=3):
    err=None
    for a in range(tries):
        try:
            resp=requests.post(TAP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",MAXREC="500000",QUERY=adql),headers=HDR,timeout=300)
            if resp.status_code!=200 or resp.text.lstrip().startswith("<"): raise RuntimeError(resp.text[:200])
            return pd.read_csv(io.StringIO(resp.text),dtype={"source_id":str})
        except Exception as e: err=e; time.sleep(3*(a+1))
    raise err
gaia=None; canary=""
try:
    can=tap(f"SELECT TOP 5 g.source_id,g.ra,g.dec,g.phot_g_mean_mag FROM gaiadr4.gaia_source AS g WHERE 1=CONTAINS(POINT({Q}ICRS{Q},g.ra,g.dec),CIRCLE({Q}ICRS{Q},101.287,-16.717,0.1))",tries=2)
    canary=f"sirius_rows={len(can)}"; print("canary",canary,flush=True)
    INFLAGS=["in_vari_agn","in_vari_cepheid","in_vari_classifier_feature","in_vari_classifier_result","in_vari_compact_companion","in_vari_eclipsing_binary","in_vari_flaring_star","in_vari_gvd_classifier_feature","in_vari_long_period_variable","in_vari_microlensing","in_vari_planetary_transit","in_vari_pms_oscillator","in_vari_rotation_modulation","in_vari_rrlyrae","in_vari_short_timescale","in_vari_unsupervised","in_vari_yso"]
    cache=os.path.join(OUT,"gaia_dr4vari_cone.csv")
    if os.path.exists(cache): gaia=pd.read_csv(cache,dtype={"source_id":str})
    else:
        adql=("SELECT g.source_id,g.ra,g.dec,g.pmra,g.pmdec,g.ref_epoch,g.phot_g_mean_mag,s.range_mag_g_fov,"+",".join("s."+c for c in INFLAGS)+
              f" FROM gaiadr4.gaia_source AS g JOIN gaiadr4.vari_summary AS s ON g.source_id=s.source_id WHERE 1=CONTAINS(POINT({Q}ICRS{Q},g.ra,g.dec),CIRCLE({Q}ICRS{Q},52.80,-52.55,0.9))")
        gaia=tap(adql); gaia.to_csv(cache,index=False); print("gaia cone rows",len(gaia),flush=True)
except Exception as e:
    print("GAIA NOT_CHECKED",repr(e)[:300],flush=True); canary=f"FAILED {repr(e)[:200]}"
open(os.path.join(OUT,"gaia_canary.txt"),"w").write(canary+"\n")
# Skydex
Qdf=R[R.idx.isin(sel_idx)][["idx","ra","dec"]].copy(); Qdf.to_csv(os.path.join(OUT,"skydex_query.csv"),index=False)
cp=subprocess.run([".venv/bin/python","code/skydex/match.py","--csv",os.path.join(OUT,"skydex_query.csv"),"--ra-col","ra","--dec-col","dec","--id-col","idx","--radius","5","--out",os.path.join(OUT,"skydex_matches.csv")],cwd=ROOT,capture_output=True,text=True,timeout=900)
print("skydex rc",cp.returncode,cp.stdout[-1500:],cp.stderr[-500:],flush=True)
sk={}
if os.path.exists(os.path.join(OUT,"skydex_matches.csv")):
    SM=pd.read_csv(os.path.join(OUT,"skydex_matches.csv"))
    if len(SM):
        SM=SM.sort_values("sep_arcsec")
        for _,r in SM.iterrows():
            try: ii=int(float(r["query"]))
            except Exception: continue
            if ii not in sk: sk[ii]=(float(r.sep_arcsec),str(r.finding_id))
# SIMBAD canary + PASS cones
STAP="https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"; SH={"User-Agent":"sky-1061varnative/1.0 public-data research read-only TAP"}
def stap(q):
    err=None
    for a in range(3):
        try:
            resp=requests.post(STAP,data={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":q},headers=SH,timeout=90); resp.raise_for_status(); return resp.text
        except Exception as e: err=e
    raise err
def scone(ra,dec):
    q=f"SELECT TOP 5 main_id, otype, ra, dec FROM basic WHERE CONTAINS(POINT({Q}ICRS{Q}, ra, dec), CIRCLE({Q}ICRS{Q}, {ra:.6f}, {dec:.6f}, {5/3600:.6f})) = 1"
    return stap(q)
simbad={}; scan_ok=False; scan_txt=""
try:
    ct=scone(279.23473479-0.0,38.78368896)  # Vega centre but 5as cone may miss; use wider below
    scan_txt=ct[:200]
except Exception as e: scan_txt=repr(e)[:200]
try:
    q=f"SELECT TOP 5 main_id, otype, ra, dec FROM basic WHERE CONTAINS(POINT({Q}ICRS{Q}, ra, dec), CIRCLE({Q}ICRS{Q}, 279.234735, 38.783689, {10/3600:.6f})) = 1"
    ct=stap(q); lines=[x for x in ct.strip().splitlines() if x.strip()]; scan_ok=("alf Lyr" in ct); scan_txt=";".join(lines[:3]); print("SIMBAD canary (Vega = * alf Lyr must be present in 10as cone)",scan_ok,scan_txt[:300],flush=True)
except Exception as e: print("SIMBAD canary FAILED",repr(e)[:200],flush=True)
for idx in pass_idx:
    r=R[R.idx==idx].iloc[0]
    if not scan_ok: simbad[idx]=dict(simbad_status="NOT_CHECKED",simbad_main_id="",simbad_otype="",simbad_raw="canary failed"); continue
    try:
        txt=scone(float(r.ra),float(r.dec)); lines=[x for x in txt.strip().splitlines() if x.strip()]; body=lines[1:] if len(lines)>1 else []
        if body: simbad[idx]=dict(simbad_status="HIT",simbad_main_id=body[0].split(",")[0].strip(),simbad_otype=body[0].split(",")[1].strip() if "," in body[0] else "",simbad_raw=";".join(body[:2]))
        else: simbad[idx]=dict(simbad_status="NO_HIT",simbad_main_id="",simbad_otype="",simbad_raw="")
    except Exception as e: simbad[idx]=dict(simbad_status="NOT_CHECKED",simbad_main_id="",simbad_otype="",simbad_raw=repr(e)[:200])
open(os.path.join(OUT,"simbad_canary.txt"),"w").write(f"ok={scan_ok}\n{scan_txt}\n")
# Gaia match within 2as (catalogue pos; PM propagation to 2026.81 if pm present)
out=[]
for idx in sel_idx:
    r=R[R.idx==idx].iloc[0]; dra=float(r.ra); ddec=float(r.dec)
    g_label="GAIA_NOT_CHECKED"; g_sid=""; g_sep=np.nan; g_flags=""
    if gaia is not None and len(gaia):
        ra=gaia.ra.values.astype(float); dec=gaia.dec.values.astype(float)
        # propagate to 2026.81 where pm available
        try:
            pmra=gaia.pmra.values.astype(float); pmdec=gaia.pmdec.values.astype(float); ref=gaia.ref_epoch.values.astype(float)
            dtb=np.where(np.isfinite(ref),2026.81-ref,0.0); dtb=np.where(np.isfinite(pmra),dtb,0.0)
            ra=ra+np.where(np.isfinite(pmra),pmra,0)*dtb/3.6e6/np.maximum(np.cos(np.radians(dec)),0.2); dec=dec+np.where(np.isfinite(pmdec),pmdec,0)*dtb/3.6e6
        except Exception: pass
        sep=np.hypot((ra-dra)*np.cos(np.radians(ddec)),dec-ddec)*3600
        j=int(np.argmin(sep))
        if sep[j]<=2.0:
            INFLAGS=["in_vari_agn","in_vari_cepheid","in_vari_classifier_feature","in_vari_classifier_result","in_vari_compact_companion","in_vari_eclipsing_binary","in_vari_flaring_star","in_vari_gvd_classifier_feature","in_vari_long_period_variable","in_vari_microlensing","in_vari_planetary_transit","in_vari_pms_oscillator","in_vari_rotation_modulation","in_vari_rrlyrae","in_vari_short_timescale","in_vari_unsupervised","in_vari_yso"]
            flags=[c for c in INFLAGS if str(gaia.iloc[j].get(c,"")).lower()=="true"]
            g_label="DR4_VARI_MATCH"; g_sid=str(gaia.iloc[j].source_id); g_sep=float(sep[j]); g_flags=";".join(flags)
        else: g_label="NO_DR4_VARI"; g_sep=float(sep[j])
    skv=sk.get(idx,(np.nan,"")); tier="PASS" if idx in pass_idx else "NEAR_MISS"
    sb=simbad.get(idx,dict(simbad_status="NOT_QUERIED_NOT_PASS",simbad_main_id="",simbad_otype=""))
    unknown=bool(tier=="PASS" and g_label=="NO_DR4_VARI" and not (pd.notna(skv[0]) and float(skv[0])<5.0))
    out.append(dict(idx=idx,tier=tier,ra=dra,dec=ddec,mag_med=float(r.mag_med),n=int(r.n),power=float(r.power),f_best=float(r.f_best),P_best=float(r.P_best),A_obs=float(r.A_obs),dchi2=float(r.dchi2),fap_analytic=float(r.fap_analytic),top5_peaks=info[idx]["top5"],alias_family_periods_d=info[idx]["alias_periods"],alias_flag=info[idx]["alias_flag"],dtblock_d=info[idx]["dtblock"],dr4_label=g_label,dr4_source_id=g_sid,dr4_sep_arcsec=g_sep,dr4_flags=g_flags,skydex_sep_arcsec=skv[0],skydex_finding=skv[1],simbad_status=sb.get("simbad_status",""),simbad_main_id=sb.get("simbad_main_id",""),simbad_otype=sb.get("simbad_otype",""),unknown_prepixel=unknown))
O=pd.DataFrame(out); O.to_csv(os.path.join(OUT,"dispositions.csv"),index=False)
if len(V):
    O=O.merge(V,on="idx",how="left")
    if "tier_y" in O.columns: O=O.drop(columns=["tier_y"]).rename(columns={"tier_x":"tier"})
    O.to_csv(os.path.join(OUT,"dispositions.csv"),index=False)
U=O[O.unknown_prepixel]; U.to_csv(os.path.join(OUT,"unknown_prepixel.csv"),index=False)
print("unknown_prepixel",len(U),flush=True)
if len(U): print(U[["idx","ra","dec","P_best","A_obs","dchi2","dr4_label","simbad_status"]].to_string(index=False),flush=True)
print("04 DONE",round(time.time()-t0,1),flush=True)
