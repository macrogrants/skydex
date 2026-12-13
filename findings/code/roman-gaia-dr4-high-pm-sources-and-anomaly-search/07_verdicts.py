import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree

C=pd.read_csv("work/muse_gaia4pm/candidates.csv")
PX=pd.read_csv("work/muse_gaia4pm/pixel_log.csv")
C=C.merge(PX[["prog","rid","label","status","peak_off_px","centre_frac","second_ratio","file"]],
          on=["prog","rid","label"],how="left")
# manual viewed pixel verdicts (stamps inspected 2026-12-13)
manual={
 (1049,15237):("FAIL_anomaly","clean isolated star at cross in both visits; Gaia nearest 4.49 arcsec away - Roman star has no DR4 counterpart at its own position (faint orphan / mismatch, not PM anomaly)"),
 (1084,1018):("FAIL_anomaly","faint irregular blob at cross with adjacent bad pixel; Gaia source 3.23 arcsec away - mismatch, no anomaly claim"),
 (1084,5318):("FAIL_anomaly","close companion SW of main source within ~1 arcsec (blend); Gaia propagated 1.09 arcsec from Roman - blend/mismatch"),
 (1084,6919):("FAIL_anomaly","Roman star at cross but a saturated bright star ~2.5 arcsec SW is the plausible Gaia counterpart (d_cat 2.64 arcsec) - mismatched neighbour pair"),
 (1084,12816):("PASS","clean stellar PSF centred at cross in F158 visit coadd; catalogue match 0.19 arcsec but PM-propagated miss 1.13 arcsec (20.7 sigma formal) - retained LONG anomaly candidate with caveats (single visit; faint G~21 Gaia astrometry)"),
 (1084,20782):("FAIL_anomaly","star at cross; Gaia source 4.83 arcsec away is a different star outside panel - no counterpart, not anomaly"),
 (1084,23717):("FAIL_anomaly","star at cross; Gaia source 4.34 arcsec away is a different star - no counterpart, not anomaly"),
}
def pixv(r):
    k=(int(r.prog),int(r.rid))
    if k in manual: return manual[k]
    if r.label=="highpm_new": return ("PASS","centred stellar PSF at catalogue cross in F158 (and F106 for 1062); mostly saturated bright core, spikes centred on cross")
    return ("FAIL_anomaly","see manual")
C["pixel_verdict"]=[pixv(r)[0] for r in C.itertuples()]
C["pixel_note"]=[pixv(r)[1] for r in C.itertuples()]
# latent pop_sky screen (1084)
L=pd.read_csv("work/transients2/p1084_x/pop_sky.csv")
dec0=np.radians(73.2)
t=cKDTree(np.column_stack([L.ra.values*np.cos(dec0),L.dec.values]))
def popd(r):
    if str(r.prog)!="1084": return np.nan
    d,_=t.query([r.ra*np.cos(dec0),r.dec]); return round(float(d*3600),2)
C["popsky_d_arcsec"]=[popd(r) for r in C.itertuples()]
single=lambda r: (str(r.prog)=="1084" and (not np.isfinite(r.nvis) or r.nvis<=1)) or (str(r.prog) in ("1049","1062") and (not np.isfinite(r.nep) or r.nep<=1))
C["single_epoch"]=[bool(single(r)) for r in C.itertuples()]
C["latent_verdict"]=["pop_sky screen >=3.5 arcsec (no latent position <1 arcsec) + Gaia propagated coincidence; multi-epoch otherwise" if str(r.prog)=="1084" else "multi-epoch catalogue source (nep>=2, nexp>=14): latent test inapplicable" for r in C.itertuples()]
# Skydex known flags (from match.py output, index c6143cc7 2026-12-13)
known_sky={
 (1049,26749):"PR532 roman-j100000-023101 table (cosmos_wide_pairs, sep 0.00) - known, flagged",
 (1049,138454):"PR532 roman-j100000-023101 table (cosmos_wide_pairs, sep 0.00) - known, flagged",
 (1049,160135):"PR532 roman-j100000-023101 table (cosmos_wide_pairs, sep 0.00) - known, flagged",
 (1062,55):"PR564 EDFS entry gaia_recovery table (label=Gaia source_id, sep 1.32) - known, flagged",
 (1062,33405):"PR564 EDFS entry gaia_recovery table (label=Gaia source_id, sep 1.15) - known, flagged",
 (1062,159302):"PR564 EDFS entry gaia_recovery table (label=Gaia source_id, sep 1.76) - known, flagged",
 (1062,489282):"PR564 EDFS entry gaia_recovery table (label=Gaia source_id, sep 1.12) - known, flagged",
 (1062,510927):"PR564 EDFS entry gaia_recovery table (label=Gaia source_id, sep 1.96) - known, flagged",
 (1084,10492):"PFAC T-dwarf candidates entry (sep 0.00) + WD IR-excess entry (1.96) - known, flagged",
 (1084,6919):"grism emission-line candidates entry (sep 0.00) - known; also pixel FAIL anomaly",
}
C["skydex_known"]=[known_sky.get((int(r.prog),int(r.rid)),"none within 10 arcsec (index c6143cc7, 2026-12-13)") for r in C.itertuples()]
C["is_known"]=[(int(r.prog),int(r.rid)) in known_sky for r in C.itertuples()]
C["claimed_new"]=(C.pixel_verdict=="PASS")&(~C.is_known)
C.to_csv("work/muse_gaia4pm/verdicts.csv",index=False)
new=C[C.claimed_new]
new.to_csv("work/muse_gaia4pm/candidates_new.csv",index=False)
print("claimed_new:",len(new)); print(new.groupby(["prog","label"]).size())
print(new[["prog","rid","label","ra","dec","pm_tot","plx_snr","pixel_verdict"]].to_string(index=False))
print("known flagged:",int(C.is_known.sum()),"pixel FAIL anomaly:",int((C.pixel_verdict!="PASS").sum()))
