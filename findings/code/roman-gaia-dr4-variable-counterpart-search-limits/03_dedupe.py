import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Dedupe vs DR3-era lists on disk + Skydex index (RULES sec.5). Runs match.py --csv on primary matches.
import numpy as np, pandas as pd, subprocess, sys
from scipy.spatial import cKDTree
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
OUT=os.path.join(ROOT,"work/muse_gaia4var/results")
def yr_of_mjd(mjd): return 2000.0+(np.asarray(mjd)-51544.5)/365.25
audit=[]
# PFAC DR3 list (gaiavars raw)
p3=pd.read_csv(os.path.join(ROOT,"work/muse_gaiavars/raw/vari_summary.csv"),dtype={"source_id":str})
dr3_ids=set(p3.source_id.astype(str)); audit.append(f"PFAC DR3 vari_summary ids={len(dr3_ids)} cols={list(p3.columns)}")
# 1062 list
p1062=pd.read_csv(os.path.join(ROOT,"work/transients/hltds1062/gaia_variables.csv"),dtype={"Source":str})
ids1062=set(p1062.Source.astype(str)); audit.append(f"1062 gaia_variables ids={len(ids1062)}")
for prog in ("1049","1062","1084"):
    G=pd.read_csv(os.path.join(OUT,f"gaia_dr4_assembled_{prog}.csv"),dtype={"source_id":str})
    G["dr3_id_match"]=False; G["dr3_pos_match"]=False
    if prog=="1084":
        G.loc[G.source_id.isin(dr3_ids),"dr3_id_match"]=True
        # position dedupe: propagate DR3 (epoch 2016.0 assumed, gaiavars audit) and use DR4 rows already at roman epoch (ra_prop)
        medyr=float(G.roman_med_yr.iloc[0]); dt3=medyr-2016.0
        ra3=p3.ra.values.copy(); dec3=p3.dec.values.copy()
        ok=np.isfinite(p3.pmra.values)&np.isfinite(p3.pmdec.values)
        ra3[ok]+=(p3.pmra.values[ok]*dt3/3.6e6)/np.cos(np.radians(p3.dec.values[ok])); dec3[ok]+=p3.pmdec.values[ok]*dt3/3.6e6
        cosd=np.cos(np.radians(float(np.median(G.dec.values))))
        tree=cKDTree(np.column_stack([ra3*cosd,dec3]))
        d,i=tree.query(np.column_stack([G.ra_prop.values*cosd,G.dec_prop.values]))
        G["dr3_nearest_arcsec"]=d*3600.0; G.loc[d*3600.0<=1.0,"dr3_pos_match"]=True
        audit.append(f"1084 DR3 id-overlap={int(G.dr3_id_match.sum())} pos-overlap<=1arcsec={int(G.dr3_pos_match.sum())} of {len(G)}")
    if prog=="1062":
        G.loc[G.source_id.isin(ids1062),"dr3_id_match"]=True
        audit.append(f"1062 DR3-list id-overlap={int(G.dr3_id_match.sum())} of {len(G)} (list coverage: positions absent in that csv, exact-id only)")
    if prog=="1049":
        audit.append("1049: no DR3 vari list on disk found for COSMOS (muse_gaiavars PFAC-only; m13/lmc/bulge ext tables are other fields) — DR3 dedupe NOT CHECKED for 1049 beyond Skydex (sec.5d)")
    G["prior_dr3"]=G.dr3_id_match|G.dr3_pos_match
    # Skydex via match.py --csv on primary+secondary matched rows (ra/dec = roman master positions stored? use ra_prop/dec_prop)
    sub=G[G.tier.isin(["primary_pm","secondary_nopm_cat"])].copy()
    sub[["ra_prop","dec_prop","source_id"]].rename(columns={"ra_prop":"ra","dec_prop":"dec"}).to_csv(os.path.join(OUT,f"skydex_in_{prog}.csv"),index=False)
    r=subprocess.run([sys.executable,"code/skydex/match.py","--csv",f"work/muse_gaia4var/results/skydex_in_{prog}.csv","--ra-col","ra","--dec-col","dec","--id-col","source_id","--radius","5","--out",f"work/muse_gaia4var/results/skydex_out_{prog}.csv"],cwd=ROOT,capture_output=True,text=True)
    audit.append(f"{prog} skydex match.py exit={r.returncode} stdout_tail={r.stdout[-300:]!r} stderr_tail={r.stderr[-300:]!r}")
    try:
        sk=pd.read_csv(os.path.join(OUT,f"skydex_out_{prog}.csv"))
        audit.append(f"{prog} skydex_out rows={len(sk)} cols={list(sk.columns)}")
        # columns vary; flag any row
        hit_ids=set()
        if len(sk) and "query" in sk.columns:
            hit_ids=set(sk["query"].astype(str).tolist())  # match.py --csv echoes our id in 'query'
        audit.append(f"{prog} skydex_hit_ids={len(hit_ids)}")
        G["skydex_hit"]=G.source_id.isin(hit_ids)
    except Exception as e:
        G["skydex_hit"]=False; audit.append(f"{prog} skydex_out unreadable {e!r}")
    G["prior_known"]=G.prior_dr3|G.skydex_hit
    G["novel_dr4"]=(G.tier=="primary_pm")&(~G.prior_known)
    G.to_csv(os.path.join(OUT,f"deduped_{prog}.csv"),index=False)
    audit.append(f"{prog} primary={int((G.tier=='primary_pm').sum())} prior_known(primary)={int(((G.tier=='primary_pm')&G.prior_known).sum())} novel_dr4_primary={int(G.novel_dr4.sum())}")
open(os.path.join(OUT,"dedupe_audit.txt"),"w").write("\n".join(audit)+"\n")
print("\n".join(audit))
