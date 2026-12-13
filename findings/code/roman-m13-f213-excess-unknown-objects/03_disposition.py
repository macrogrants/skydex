import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Disposition of all 15 TierP passers: on-disk SIMBAD field, Gaia DR3 (startable),
# Gaia DR4 cached cone (propagated), fresh SIMBAD TAP cones, visit-1 colour.
import io, json, urllib.parse, datetime, requests, numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT="the project root"; W=f"{ROOT}/work/muse_m13213excess"
P=pd.read_parquet(f"{W}/passers_P.parquet")
V=pd.read_csv(f"{W}/pixel_checks_v2.csv")
def keyfn(df): return list(zip(np.round(df.ra.values,9),np.round(df.dec.values,9)))
vmap={k:i for i,k in enumerate(keyfn(V))}
idx=[vmap[k] for k in keyfn(P)]
for c in ["y_psf_L4","psfcolour_pass","latent2v2_pass","pixel_pass_v2","ap_y_v1"]:
    P[c]=V[c].values[idx]
RA0,DEC0=250.4218,36.4599; cosd=np.cos(np.radians(DEC0))
def tp(ra,dec): return np.c_[(np.asarray(ra,float)-RA0)*cosd*3600.0,(np.asarray(dec,float)-DEC0)*3600.0]
def nearest(df_ra,df_dec,ra,dec):
    tr=cKDTree(tp(df_ra,df_dec)); dd,ii=tr.query(tp([ra],[dec]),k=1); return float(dd[0]),int(ii[0])
# on-disk SIMBAD field
sim=pd.read_csv(f"{ROOT}/work/m13/ext/simbad_field_0p75deg.csv")
# Gaia DR4 cached cone, propagate 2017.5 -> 2026.87 (Roman visit-2 epoch)
dr4=pd.read_csv(f"{ROOT}/work/muse_gaiadr4m13/results/dr4_cone_classified.csv")
dt=2026.87-2017.5
dr4["ra_p"]=dr4.ra + dr4.pmra*dt/(3.6e6*np.cos(np.radians(dr4.dec)))
dr4["dec_p"]=dr4.dec + dr4.pmdec*dt/3.6e6
dr4=dr4[np.isfinite(dr4.ra_p)&np.isfinite(dr4.dec_p)].reset_index(drop=True)
print(f"SIMBAD field rows={len(sim)} DR4 cone rows={len(dr4)}",flush=True)
# fresh SIMBAD canary + per-target cones
H={"User-Agent":"astro-catalog-client/1.0"}; EP="https://simbad.harvard.edu/simbad/sim-tap/sync"
def tap(q,label):
    url=EP+"?"+urllib.parse.urlencode({"request":"doQuery","lang":"ADQL","query":q,"format":"csv"})
    for attempt in (1,2,3,4):
        try:
            r=requests.get(url,headers=H,timeout=120)
            if r.status_code==200:
                t=r.text.strip(); return pd.read_csv(io.StringIO(t)) if len(t.splitlines())>=2 else pd.DataFrame(columns=["main_id","ra","dec","otype","sp_type"])
            print(label,"attempt",attempt,"status",r.status_code,flush=True)
        except Exception as e:
            print(label,"attempt",attempt,"ERR",type(e).__name__,flush=True)
    return None
print(datetime.datetime.now(datetime.timezone.utc).isoformat(),flush=True)
ctrl=tap("SELECT TOP 20 main_id, ra, dec, otype FROM basic WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',250.4218,36.4599,0.01))","CANARY_CONE")
canary_ok=bool(ctrl is not None and len(ctrl) and any((chr(54)+chr(50)+chr(48)+chr(53) in str(x) or chr(77)+chr(49)+chr(51) in str(x)) for x in ctrl.main_id))
print("CANARY NGC6205 ok=",canary_ok, ctrl.to_string() if ctrl is not None and len(ctrl) else ctrl,flush=True)
fresh={}
if canary_ok:
    for i,r in P.iterrows():
        q=("SELECT TOP 50 main_id, ra, dec, otype, sp_type FROM basic WHERE "
           "1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%.8f,%.8f,%.6f))"%(float(r.ra),float(r.dec),5.0/3600.0))
        res=tap(q,f"cone_i{i}")
        fresh[i]=res
        print(f"fresh i={i} rows={0 if res is None else len(res)}",flush=True)
rows=[]
for i,r in P.iterrows():
    row=dict(ra=float(r.ra),dec=float(r.dec),stratum=str(r.stratum),r_arcmin=float(r.r_arcmin),
             m_f213=float(r.m_f213),m_f158=float(r.m_f158),y=float(r.y),y2=float(r.y2),r_resid=float(r.r_resid),
             sigmin=float(r.sigmin),nn=float(r.nn),pixel_pass_v2=bool(r.pixel_pass_v2),y_psf_L4=float(r.y_psf_L4),
             pm_member=str(r.pm_member) if "pm_member" in P else "")
    # SIMBAD field on-disk
    dd,ii=nearest(sim.ra.values,sim.dec.values,row["ra"],row["dec"])
    row["simbad_field_sep_as"]=dd; row["simbad_field_name"]=str(sim.main_id.iloc[ii]) if dd<5 else ""
    row["simbad_field_otype"]=str(sim.otype.iloc[ii]) if dd<5 else ""
    row["simbad_field_match2"]=bool(dd<2.0)
    # Gaia DR3 via startable
    gid=r.gaia_source_id if "gaia_source_id" in P else np.nan
    gsep=r.gaia_sep if "gaia_sep" in P else np.nan
    row["gaia_dr3_id"]=str(gid) if pd.notna(gid) else ""; row["gaia_dr3_sep_as"]=float(gsep) if pd.notna(gsep) else np.nan
    row["gaia_dr3_match"]=bool(pd.notna(gid) and pd.notna(gsep) and float(gsep)<1.0)
    # Gaia DR4 cached propagated
    dd4,ii4=nearest(dr4.ra_p.values,dr4.dec_p.values,row["ra"],row["dec"])
    row["gaia_dr4_sep_as"]=dd4; row["gaia_dr4_id"]=str(int(dr4.source_id.iloc[ii4])) if dd4<2 else ""
    row["gaia_dr4_match"]=bool(dd4<1.0); row["gaia_dr4_G"]=float(dr4.phot_g_mean_mag.iloc[ii4]) if dd4<2 else np.nan
    row["gaia_dr4_bprp"]=float(dr4.bp_rp.iloc[ii4]) if dd4<2 else np.nan
    row["gaia_dr4_pmverdict"]=str(dr4.pm_verdict.iloc[ii4]) if dd4<2 else ""
    # fresh SIMBAD
    row["simbad_fresh_n5"]=0; row["simbad_fresh_name"]=""; row["simbad_fresh_otype"]=""; row["simbad_fresh_sep_as"]=np.nan; row["simbad_fresh_match2"]=False
    row["simbad_fresh_status"]="not_checked_canary_failed" if not canary_ok else "checked"
    if canary_ok:
        res=fresh.get(i)
        if res is None: row["simbad_fresh_status"]="not_checked_query_failed"
        elif len(res):
            dd5,ii5=nearest(res.ra.values,res.dec.values,row["ra"],row["dec"])
            row["simbad_fresh_n5"]=int(len(res)); row["simbad_fresh_sep_as"]=dd5
            row["simbad_fresh_name"]=str(res.main_id.iloc[ii5]); row["simbad_fresh_otype"]=str(res.otype.iloc[ii5])
            row["simbad_fresh_match2"]=bool(dd5<2.0)
    # visit-1 colour diagnostic
    if np.isfinite(r.m_f087_d0) and np.isfinite(r.m_f213_d0):
        row["y_d0"]=float(r.m_f087_d0-r.m_f213_d0); row["y_d0_agree05"]=bool(abs(row["y_d0"]-row["y"])<=0.5)
    else:
        row["y_d0"]=np.nan; row["y_d0_agree05"]=False
    known=bool(row["simbad_field_match2"] or row["gaia_dr3_match"] or row["gaia_dr4_match"] or row["simbad_fresh_match2"])
    row["known_any"]=known
    if known: row["verdict_pre_skydex"]="known_catalogued"
    elif row["pixel_pass_v2"]: row["verdict_pre_skydex"]="unknown_pixel_pass"
    else: row["verdict_pre_skydex"]="artefact_pixel_fail"
    row["potential_orphan_overlap"]=bool((not row["gaia_dr3_match"]) and (not row["gaia_dr4_match"]) and row["r_arcmin"]>=2.0)
    rows.append(row)
D=pd.DataFrame(rows); D.to_csv(f"{W}/disposition_pre_skydex.csv",index=False)
print(D[["ra","dec","verdict_pre_skydex","simbad_field_match2","simbad_field_name","gaia_dr3_match","gaia_dr4_match","gaia_dr4_sep_as","simbad_fresh_match2","simbad_fresh_name","y_d0"]].to_string(index=False),flush=True)
print(D.verdict_pre_skydex.value_counts().to_dict(),flush=True)
# skydex input (all passers)
inp=P[["ra","dec"]].copy(); inp["id"]=[f"m13213_{i}" for i in range(len(inp))]
inp.to_csv(f"{W}/skydex_input.csv",index=False)
print("DISPOSITION_DONE canary=",canary_ok,flush=True)
