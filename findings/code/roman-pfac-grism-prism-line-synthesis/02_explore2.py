import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1"); os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import pandas as pd, numpy as np, glob
out=[]
def p(*a): out.append(" ".join(str(x) for x in a))
def sep_arcsec(ra1,dec1,ra2,dec2):
    # small-angle, cos(dec) scaled; sanity-checked in merge script too
    return np.hypot((ra1-ra2)*np.cos(np.radians(dec1)), dec1-dec2)*3600.0

prism_search=pd.read_csv("work/muse_prism/search_all.csv",low_memory=False)
grism_all=pd.read_csv("work/muse_grism/spec/objects_cand_allbright.csv")
grism_merged=pd.read_csv("work/muse_grism/candidates_all_merged.csv",low_memory=False)
grism_cov=pd.read_csv("work/muse_grism/spec/coverage_cand_pfac.csv",low_memory=False)
WATCH=["pfac_030798","pfac_032485","pfac_033626","prism_021570","prism_022898","prism_043865","prism_052727","prism_065465","prism_079687"]
for cid in WATCH:
    r=prism_search[prism_search.cid==cid]
    if not len(r): p(cid,"NOT IN PRISM SEARCH_ALL"); continue
    r=r.iloc[0]
    d=sep_arcsec(r.ra,r.dec,grism_all.ra.values,grism_all.dec.values)
    i=int(np.argmin(d)); g=grism_all.iloc[i]
    gm=grism_merged[grism_merged.cid==g.cid]
    cov=grism_cov[grism_cov.cid==g.cid]
    p(f"\n{cid} prism_ra={r.ra:.6f} dec={r.dec:.6f} m158={r.m_f158:.2f} prism_lam={r.lam_max} tol={r.tol_nm}")
    p(f"  nearest grism_allbright: {g.cid} sep={d[i]:.3f}arcsec m158={g.m_f158:.2f} kind={g.kind} in_merged1673={len(gm)>0}")
    if len(gm):
        m=gm.iloc[0]; p(f"  merged: n={m.n_frames} max_sn={m.max_sn:.2f} lam_max={m.lam_max} flux={m.line_flux_1e17:.1f} cmag={m.cmag_at} fnu={m.fnu_ratio_med} h1={m.h1_sn:.2f} h2={m.h2_sn:.2f} blankmaxmax={m.blank_max_max:.2f}")
    if len(cov):
        p("  grism coverage rows:",len(cov),"detectors:",sorted(cov.detector.unique().tolist()))
        p("   usable-det (WFI01/02/03) rows:",int(cov.detector.isin(["WFI01","WFI02","WFI03"]).sum()))
    # exact cid in grism tables?
    p("  exact cid in grism_allbright:", bool((grism_all.cid==cid).any()), " in merged:", bool((grism_merged.cid==cid).any()))
    # stack npz for matched id
    for cand in [cid,g.cid]:
        f=f"work/muse_grism/spec/stack/GRISM_{cand}.npz"
        if os.path.exists(f):
            z=np.load(f,allow_pickle=False)
            p(f"  stack npz {cand}: keys={list(z.keys())} lam {float(np.nanmin(z['lam'])):.0f}-{float(np.nanmax(z['lam'])):.0f} n={len(z['lam'])}")
            lam=z["lam"]; sn=np.where(z["sigma"]>0,z["flux"]/z["sigma"],np.nan)
            for lab,lo in [("prism_lam",float(r.lam_max)),("prism_lam-10..+10 window max",None)]:
                pass
            k=np.abs(lam-float(r.lam_max))<=10
            if k.sum(): p(f"    grism at prism lam {r.lam_max}: maxSN_in_+-10nm={np.nanmax(sn[k]):.2f} flux_at_max={z['flux'][k][np.nanargmax(sn[k])]:.2f} sigma_med_window={np.nanmedian(z['sigma'][k]):.2f}")
            k2=np.abs(lam-float(r.lam_max))<=float(r.tol_nm)
            if k2.sum(): p(f"    grism at prism lam +-tol({r.tol_nm:.0f}nm): maxSN={np.nanmax(sn[k2]):.2f} at {lam[k2][np.nanargmax(sn[k2])]:.0f}nm")
            break

# known-pair sanity for sep function: PFAC pair pfac_004661 vs pfac_001139 positions ~0.27deg apart
a=prism_search[prism_search.cid=="pfac_004661"].iloc[0]; b=prism_search[prism_search.cid=="pfac_001139"].iloc[0]
p(f"\nSANITY sep 004661-001139 = {sep_arcsec(a.ra,a.dec,b.ra,b.dec):.1f} arcsec (expect ~1000 arcsec: dra=0.193deg*cos73=0.056deg=203arcsec? dec diff 0.212deg=763arcsec -> ~790)")

# stack npz inventory for 18 + excl5
p("\nSTACK NPZ presence:")
for cid in ["pfac_004661","pfac_018176","pfac_007237","pfac_026233","pfac_010943","pfac_030258","pfac_019373","pfac_001786","pfac_032769","pfac_001507","pfac_012527","pfac_035670","pfac_026848","pfac_005605","pfac_037719","pfac_000014","pfac_001139","pfac_021166","pfac_036296","pfac_004970","pfac_003398","pfac_011820","pfac_011833"]:
    p(" ",cid, os.path.exists(f"work/muse_grism/spec/stack/GRISM_{cid}.npz"))
p("\nPRISM stack presence (18):")
import glob as G
pfiles=sorted(G.glob("work/muse_prism/spec/stack*/*.npz"))[:5]; p(" prism stack glob sample:",pfiles)
p(" prism stack dirs:",sorted(G.glob("work/muse_prism/spec/stack*")))
open("work/muse_linesynth/explore2.txt","w").write("\n".join(out))
print("\n".join(out))
