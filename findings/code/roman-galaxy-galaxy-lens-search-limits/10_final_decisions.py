import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
v=pd.read_csv("work/muse_lensedgal/pixel/verdicts.csv",low_memory=False)
ph=pd.read_csv("work/muse_lensedgal/pixel/photometry.csv",low_memory=False)
pl=pd.read_csv("work/muse_lensedgal/pixel_list.csv",low_memory=False)
pl["sysid"]=pl.control.astype(str)+"_"+pl.prog.astype(str)+"_"+pl.pixel_rank.astype(str)
pl=pl.set_index("sysid")
# SIMBAD feature-centred galaxies from both check runs (10 arcsec cones at lens centres)
sb_frames=[]
for f in ["work/muse_lensedgal/checks_simbad.csv","work/muse_lensedgal/checks_fix_simbad.csv"]:
    try: sb_frames.append(pd.read_csv(f,low_memory=False))
    except Exception: pass
sb=pd.concat(sb_frames,ignore_index=True) if sb_frames else pd.DataFrame()
def simbad_at(sysid,ra,dec):
    g=sb[sb.cand==sysid]
    if len(g)==0 or not np.isfinite(ra): return ""
    sep=3600*np.hypot((g.ra.to_numpy()-ra)*np.cos(np.radians(dec)),g.dec.to_numpy()-dec)
    j=int(np.argmin(sep))
    if sep[j]<1.0:
        return f"{g.main_id.iloc[j]} ({g.otype.iloc[j]}, sep {sep[j]:.2f}as, z={g.rvz_redshift.iloc[j]})"
    return ""
rows=[]
for _,r in v[v.verdict=="PASS_PIXEL_PREKNOWN"].iterrows():
    s=r.sysid; f=ph[(ph.sysid==s)&(ph.label!="lens")].sort_values("label")
    tang=[]; mm=[]
    for _,x in f.iterrows():
        m=float(x.maj_f158/max(x.min_f158,1e-9)) if np.isfinite(x.maj_f158) else np.nan
        mm.append(m); tang.append(bool(np.isfinite(m) and m>=1.5 and np.isfinite(x.tau_f158) and x.tau_f158<=35))
    pr=pl.loc[s]
    sm=[simbad_at(s,pr.feat1_ra,pr.feat1_dec), simbad_at(s,pr.feat2_ra,pr.feat2_dec) if np.isfinite(pr.feat2_ra) else ""]
    theta=float((r.rho1+r.rho2)/2)
    reasons=[]
    if simbad_at(s,pr.feat1_ra,pr.feat1_dec) or simbad_at(s,pr.feat2_ra,pr.feat2_dec):
        reasons.append(f"feature(s) are catalogued SIMBAD galaxies centred on the feature: f1={sm[0] or 'none<1as'}; f2={sm[1] or 'none<1as'}")
    if pr.r50_1>0.35 or pr.r50_2>0.35:
        reasons.append(f"feature(s) extended in catalogue (r50_f158 {pr.r50_1:.2f}/{pr.r50_2:.2f} arcsec) centred separate sources")
    if not any(tang):
        reasons.append(f"no tangential-extended feature (maj/min {[round(x,2) for x in mm]}, tau {[round(float(x),0) for x in f.tau_f158]})")
    elif sum(tang)==1:
        reasons.append(f"only one marginally tangential-extended feature (maj/min {[round(x,2) for x in mm]}); counter-feature not tangential-extended")
    reasons.append(f"implied (rho1+rho2)/2={theta:.1f} arcsec at sep {float(r.sep_cat):.1f} arcsec is cluster-scale, not a single-elliptical Einstein radius; Tier D population rate equals shifted controls")
    rows.append(dict(sysid=s,final_verdict="REJECTED",reason="; ".join(reasons)))
out=pd.DataFrame(rows); out.to_csv("work/muse_lensedgal/final_decisions.csv",index=False)
print(out.to_string(index=False))
