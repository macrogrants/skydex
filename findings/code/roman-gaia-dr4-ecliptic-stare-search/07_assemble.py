import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys
import pandas as pd, numpy as np, pyarrow.parquet as pq
sys.path.insert(0,"code/muse_gaiadr4ecliptic")
from common import tan_xy

W="work/muse_gaiadr4ecliptic"
log=open(f"{W}/assemble_log.txt","w")
def logmsg(s):
    print(s,flush=True); log.write(s+"\n"); log.flush()

M=pq.read_table(f"{W}/matches_dr4.parquet").to_pandas()
logmsg(f"primary DR4 matches {len(M)}")

# --- DR3 dedupe sets
dr3roman={}; dr4dr3={}
for field in M.field.unique():
    p=f"{W}/gaia/dr3roman_{field}.csv"
    if os.path.exists(p):
        d=pd.read_csv(p); dr3roman[field]=set(d.roman_rid.astype(np.int64))
    p2=f"{W}/gaia/dr4dr3_{field}.csv"
    if os.path.exists(p2):
        d=pd.read_csv(p2); dr4dr3[field]=set(d.dr4_source_id.astype(np.int64))
M["has_dr3_roman"]=M.apply(lambda r: int(r.roman_rid) in dr3roman.get(r.field,set()), axis=1)
M["has_dr3_gaia"]=M.apply(lambda r: int(r.gaia_source_id) in dr4dr3.get(r.field,set()), axis=1)
M["rank_score"]=np.maximum(np.nan_to_num(M.plx_sn.values), np.nan_to_num(M.pm_sn.values))
A=M[(~M.has_dr3_roman)&(~M.has_dr3_gaia)].copy()
A=A.sort_values(["rank_score","phot_g"], ascending=[False,True])
C=M[(M.pm_tot>100)&(M.pm_sn>=5)].copy().sort_values("pm_tot", ascending=False)
logmsg(f"A DR4-only matches {len(A)} (rank>=3: {int((A.rank_score>=3).sum())}, plx_sn>=5: {int((A.plx_sn>=5).sum())})")
logmsg(f"C highPM {len(C)}")
A.to_csv(f"{W}/candidates_A.csv", index=False)
C.to_csv(f"{W}/candidates_C.csv", index=False)

# --- tracklet (mover) exclusion positions
trk=pd.read_csv("work/muse_gaiadr4sso/tracklets.csv")
def tracklet_minsep(ra,dec,mjd):
    dt_h=(mjd-trk.mjd_utc.values)*24.0
    pra=trk.ra_deg.values + trk.rateE_as_h.values*dt_h/3600.0/np.cos(np.radians(trk.dec_deg.values))
    pdec=trk.dec_deg.values + trk.rateN_as_h.values*dt_h/3600.0
    dra=(ra-pra+180)%360-180
    sep=np.hypot(dra*np.cos(np.radians(dec))*3600, (dec-pdec)*3600)
    return float(np.min(sep)) if len(sep) else np.nan

def add_tracklet(D):
    if len(D)==0: return D
    D=D.copy()
    D["tracklet_minsep"]= [tracklet_minsep(r.roman_ra, r.roman_dec, r.roman_mjd) for r in D.itertuples()]
    D["mover_excl"]=D.tracklet_minsep<2.0
    return D
A=add_tracklet(A); C=add_tracklet(C)
A.to_csv(f"{W}/candidates_A.csv", index=False); C.to_csv(f"{W}/candidates_C.csv", index=False)
logmsg(f"A mover-excluded {int(A.mover_excl.sum()) if len(A) else 0}; C mover-excluded {int(C.mover_excl.sum()) if len(C) else 0}")

# --- B characterization
try:
    V=pq.read_table(f"{W}/vari_matches.parquet").to_pandas()
except Exception as e:
    logmsg(f"vari_matches missing {e!r}"); V=pd.DataFrame()
logmsg(f"B vari matches03 {len(V)}")

def det_stats(det, mjd_map=None):
    """det columns: rid/lab, filt, psf_flux, psf_flux_err, sn, xi, eta, mjd(optional)"""
    out={}
    if len(det)==0: return out
    for f,g in det.groupby("filt"):
        g=g[g.sn>=3]
        if len(g)>=3:
            fl=g.psf_flux.values; er=g.psf_flux_err.values
            med=np.median(fl)
            rng=(np.max(fl)-np.min(fl))/med if med!=0 else np.nan
            wmean=np.sum(fl/er**2)/np.sum(1/er**2)
            chi2=np.sum(((fl-wmean)/er)**2); dof=max(len(g)-1,1)
            out[f"range_frac_{f}"]=float(rng); out[f"chi2dof_{f}"]=float(chi2/dof); out[f"n_{f}"]=len(g)
    return out

def motion_fit(det):
    # det with xi,eta,mjd
    if len(det)<4 or "mjd" not in det or det.mjd.max()-det.mjd.min()<0.005:
        return dict(motion_rate=np.nan, motion_sig=np.nan, scatter=np.nan)
    t=(det.mjd.values-det.mjd.values.mean())*24.0
    res={}
    rates=[]
    for col in ("xi","eta"):
        y=det[col].values
        A=np.c_[t,np.ones_like(t)]
        coef, *_ = np.linalg.lstsq(A,y,rcond=None)
        pred=A@coef; resid=y-pred
        dof=max(len(y)-2,1)
        s2=np.sum(resid**2)/dof
        cov=s2*np.linalg.inv(A.T@A)
        rates.append((coef[0], np.sqrt(cov[0,0])))
    rate=np.hypot(rates[0][0],rates[1][0])
    sig=np.hypot(rates[0][0]*rates[0][1], rates[1][0]*rates[1][1])/rate if rate>0 else np.nan
    scatter=float(np.hypot(np.std(det.xi.values), np.std(det.eta.values)))
    return dict(motion_rate=float(rate), motion_sig=float(sig), scatter=scatter)

brows=[]
if len(V):
    # 303 det
    det303=pq.read_table(f"{W}/det303.parquet").to_pandas() if os.path.exists(f"{W}/det303.parquet") else pd.DataFrame()
    orion_master=None; orion_by={}
    for field in sorted(V.field.unique()):
        Vsub=V[V.field==field]
        rids=set(Vsub.roman_rid.astype(np.int64))
        logmsg(f"B field {field} n={len(Vsub)} unique_rid={len(rids)}")
        if field.startswith("s1020"):
            det=pq.read_table(f"work/ucd/{field}/det.parquet").to_pandas()
            exps=pd.read_csv(f"work/ucd/{field}/exposures.csv")
            dmap=dict(zip(exps.ie, exps.mjd))
            det=det[det.lab.isin(rids)].copy()
            det["rid"]=det.lab.values; det["mjd"]=det.ie.map(dmap)
            det_by={rid:g for rid,g in det.groupby("rid")}
        elif field=="1083_303":
            det=det303[det303.rid.isin(rids)].copy()
            det_by={rid:g for rid,g in det.groupby("rid")}
        elif field=="1083_orion":
            det_by={}
            if orion_master is None:
                orion_master=pq.read_table("work/irvar/master/orion_master.parquet").to_pandas()
                orion_by={int(r.cid):r for _,r in orion_master.iterrows()}
        else:
            det_by={}
        for _,r in Vsub.iterrows():
            rid=int(r.roman_rid); rec=dict(r)
            if field=="1083_orion":
                mrow=orion_by.get(rid)
                best_range=np.nan; sugg=False
                if mrow is not None:
                    for fc in [c for c in orion_master.columns if c.startswith("fmin_")]:
                        f=fc.replace("fmin_","")
                        fv=mrow.get(f"f_{f}",np.nan); nn=mrow.get(f"n_{f}",0)
                        if pd.notna(fv) and fv>0 and nn>=3:
                            rv=(mrow[fc]-mrow.get(f"fmax_{f}",np.nan))/fv
                            rec[f"range_frac_{f}"]=float(-rv) if pd.notna(rv) else np.nan
                            if -rv>=0.3: sugg=True
                rec["roman_suggestive"]=bool(sugg); rec["motion_rate"]=np.nan; rec["motion_sig"]=np.nan; rec["scatter"]=np.nan
                _meta=pd.read_csv(f"{W}/roman_sample_meta.csv")
                _mj=float(_meta.loc[_meta.field=="1083_orion","mjd_median"].iloc[0])
                rec["tracklet_minsep"]=tracklet_minsep(r.roman_ra, r.roman_dec, _mj)
            else:
                det=det_by.get(rid, pd.DataFrame())
                st=det_stats(det) if len(det) else {}
                rec.update(st)
                sugg=any((st.get(k,np.nan)>=0.15 and st.get(k.replace("range_frac_","chi2dof_"),0)>=5) for k in st if k.startswith("range_frac_"))
                rec["roman_suggestive"]=bool(sugg)
                mf=motion_fit(det) if len(det) else dict(motion_rate=np.nan,motion_sig=np.nan,scatter=np.nan)
                rec.update(mf)
                # roman epoch for tracklet: median det mjd or field meta
                mj=float(np.median(det.mjd.values)) if len(det) and "mjd" in det else np.nan
                rec["tracklet_minsep"]=tracklet_minsep(r.roman_ra, r.roman_dec, mj) if np.isfinite(mj) else np.nan
            rec["mover_excl"]=bool(pd.notna(rec.get("tracklet_minsep")) and rec["tracklet_minsep"]<2.0)
            brows.append(rec)
B=pd.DataFrame(brows)
if len(B):
    B["mover_excl"]=B.get("mover_excl",False)
    B.to_csv(f"{W}/vari_characterized.csv", index=False)
    logmsg(f"B suggestive {int(B.roman_suggestive.sum())} mover_excl {int(B.mover_excl.sum())}")

# --- headline shortlist
short=[]
def push(df, cat, keycols):
    for _,r in df.iterrows():
        short.append(dict(category=cat, field=r.field, gaia_source_id=int(r.gaia_source_id), roman_rid=int(r.roman_rid),
            roman_ra=float(r.roman_ra), roman_dec=float(r.roman_dec), phot_g=float(r.phot_g) if "phot_g" in r else np.nan,
            sep_arcsec=float(r.sep_arcsec), tracklet_minsep=float(r.tracklet_minsep) if pd.notna(r.get("tracklet_minsep",np.nan)) else np.nan,
            mover_excl=bool(r.get("mover_excl",False)), rank_score=float(r.get("rank_score",np.nan)) if pd.notna(r.get("rank_score",np.nan)) else np.nan,
            pm_tot=float(r.get("pm_tot",np.nan)) if "pm_tot" in r else np.nan,
            plx_sn=float(r.get("plx_sn",np.nan)) if "plx_sn" in r else np.nan))
if len(A):
    push(A.head(60), "A_dr4only", None)
    extra=A[A.plx_sn>=5]
    for _,r in extra.iterrows():
        if int(r.gaia_source_id) not in [s["gaia_source_id"] for s in short if s["category"]=="A_dr4only"]:
            push(pd.DataFrame([r]), "A_dr4only", None)
if len(C):
    push(C.head(60), "C_highpm", None)
if len(B):
    Bs=B.sort_values("trimmed_range_g_fov", ascending=False)
    push(Bs.head(40), "B_vari", None)
    # suggestive first-class: ensure all suggestive in shortlist even if beyond top40 by range
    have={(s["gaia_source_id"],s["category"]) for s in short}
    for _,r in B[B.roman_suggestive].iterrows():
        if (int(r.gaia_source_id),"B_vari") not in have:
            push(pd.DataFrame([r]), "B_vari", None)
S=pd.DataFrame(short)
S.to_csv(f"{W}/headline_shortlist.csv", index=False)
logmsg(f"shortlist {len(S)} by cat {S.category.value_counts().to_dict() if len(S) else {}}")

# summary counts
lines=[]
lines.append(f"A matches={len(M)} DR4-only={len(A)} rank>=3={int((A.rank_score>=3).sum()) if len(A) else 0} plx_sn>=5={int((A.plx_sn>=5).sum()) if len(A) else 0} mover_excl_A={int(A.mover_excl.sum()) if len(A) else 0}")
lines.append(f"C highPM(>100mas/yr,SN>=5)={len(C)} mover_excl_C={int(C.mover_excl.sum()) if len(C) else 0}")
if len(B):
    lines.append(f"B vari match03={len(B)} roman_suggestive={int(B.roman_suggestive.sum())} mover_excl_B={int(B.mover_excl.sum())}")
try:
    ms=pd.read_csv(f"{W}/match_stats.csv")
    lines.append("match_stats (real vs shifted60 max):")
    for _,r in ms.iterrows():
        lines.append(f" {r.field} {r.table} gaia={r.n_gaia} match1={r.n_match1} match03={r.n_match03} ctrl_max={r.ctrl_max}")
except Exception as e:
    lines.append(f"match_stats missing {e!r}")
open(f"{W}/summary_counts.txt","w").write("\n".join(lines)+"\n")
print("\n".join(lines), flush=True)
logmsg("ASSEMBLE DONE")
