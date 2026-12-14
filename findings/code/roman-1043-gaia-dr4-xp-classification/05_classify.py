import os, sys
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, pathlib, json
sys.path.insert(0,"code/muse_gaiadr41043xp")
from gate import gate
gate("05_classify")
from classify_lib import classify, OUT
m=pd.read_parquet(OUT/"matched_real_1043.parquet")
c=classify(m)
matched=c[c.gaia_source_id.astype(str)!=""]
print(f"roman rows {len(c)} matched rows {len(matched)} unique ids {matched.gaia_source_id.nunique()}",flush=True)
print("xp_class (all rows):",c.xp_class.value_counts().to_dict(),flush=True)
u=matched.drop_duplicates("gaia_source_id").copy()
print("xp_class (matched unique):",u.xp_class.value_counts().to_dict(),flush=True)
print("claimed_unusual rows",int(c.claimed_unusual.sum()),"unique",int(u.claimed_unusual.sum()),u.loc[u.claimed_unusual,"xp_class"].value_counts().to_dict(),flush=True)
print("hr_wd_cand unique",int(u.hr_wd_candidate.sum()),"strong MG>=10&bp<=1",int((u.hr_wd_candidate&(u.MG_plx>=10)&(u.gaia_bp_rp<=1.0)).sum()),flush=True)
print("discrepant unique",int(u.roman_discrepant.sum()),flush=True)
print("logg max (xp_ok unique):",float(np.nanmax(u.loc[u.xp_ok,"xp_logg"])) if u.xp_ok.any() else None,flush=True)
for lo,hi in [(0,15),(15,17),(17,18),(18,19),(19,20),(20,21),(21,23)]:
    q=u[(u.gaia_phot_g_mean_mag>=lo)&(u.gaia_phot_g_mean_mag<hi)]
    if len(q): print(f" G {lo}-{hi}: n={len(q)} apxp_frac={q.xp_has_apxp.mean():.3f} xp_ok_frac={q.xp_ok.mean():.3f}",flush=True)
for lo,hi in [(2,3),(3,5),(5,1e9)]:
    q=u[(u.nn_med>=lo)&(u.nn_med<hi)]
    print(f" nn_med [{lo},{hi}): unique matched {len(q)} claimed {int(q.claimed_unusual.sum())}",flush=True)
c.to_parquet(OUT/"classified_real.parquet",index=False)
u.to_parquet(OUT/"classified_unique.parquet",index=False)
json.dump(dict(roman=int(len(c)),matched_rows=int(len(matched)),unique=int(len(u)),
 classes={k:int(v) for k,v in u.xp_class.value_counts().items()},
 claimed_unique=int(u.claimed_unusual.sum()),
 hr_wd_unique=int(u.hr_wd_candidate.sum()),
 strong_hr_unique=int((u.hr_wd_candidate&(u.MG_plx>=10)&(u.gaia_bp_rp<=1.0)).sum())),
 open(OUT/"classify_summary.json","w"),indent=1)
print("done")
