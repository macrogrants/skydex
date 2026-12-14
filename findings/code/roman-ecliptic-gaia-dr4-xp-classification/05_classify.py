import os, sys
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, pathlib, json
sys.path.insert(0,"code/muse_gaiadr4eclipticxp")
from classify_lib import classify, OUT
m=pd.read_parquet(OUT/"matched_real_ecliptic.parquet")
c=classify(m)
matched=c[c.gaia_source_id.astype(str)!=""]
print(f"roman rows {len(c)} matched rows {len(matched)} unique ids {matched.gaia_source_id.nunique()}",flush=True)
print("xp_class (matched only, unique per source_id):",flush=True)
u=matched.drop_duplicates("gaia_source_id").copy()
print(u.xp_class.value_counts().to_dict(),flush=True)
print("claimed_unusual rows",int(c.claimed_unusual.sum()),"unique",int(u.claimed_unusual.sum()),u.loc[u.claimed_unusual,"xp_class"].value_counts().to_dict(),flush=True)
print("hr_wd_cand unique",int(u.hr_wd_candidate.sum()),"strong MG>=10&bp<=1",int((u.hr_wd_candidate&(u.MG_plx>=10)&(u.gaia_bp_rp<=1.0)).sum()),flush=True)
print("discrepant unique",int(u.roman_discrepant.sum()),"colour missing unique",int((~u.colour_finite).sum()),flush=True)
print("logg max (xp_ok unique):",float(np.nanmax(u.loc[u.xp_ok,"xp_logg"])) if u.xp_ok.any() else None,flush=True)
for lo,hi in [(0,15),(15,17),(17,18),(18,19),(19,20),(20,21),(21,23)]:
    q=u[(u.gaia_phot_g_mean_mag>=lo)&(u.gaia_phot_g_mean_mag<hi)]
    if len(q): print(f" G {lo}-{hi}: n={len(q)} apxp_frac={q.xp_has_apxp.mean():.3f} xp_ok_frac={q.xp_ok.mean():.3f}",flush=True)
for lo,hi in [(2,3),(3,5),(5,1e9)]:
    q=u[(u.nn_d>=lo)&(u.nn_d<hi)]
    print(f" nn [{lo},{hi}): unique matched {len(q)} claimed {int(q.claimed_unusual.sum())}",flush=True)
perf=[]
for field,g in u.groupby("field"):
    vc=g.xp_class.value_counts().to_dict()
    perf.append(dict(field=field,prog=str(g.prog.iloc[0]),unique_matched=int(len(g)),claimed_unusual=int(g.claimed_unusual.sum()),
                     WDlike=int(vc.get("WD-like",0)),subdwarflike=int(vc.get("subdwarf-like",0)),giantlike=int(vc.get("giant-like",0)),
                     dwarflike=int(vc.get("dwarf-like",0)),unclassified=int(vc.get("unclassified",0)),hr_wd=int(g.hr_wd_candidate.sum()),
                     strong_hr=int((g.hr_wd_candidate&(g.MG_plx>=10)&(g.gaia_bp_rp<=1.0)).sum())))
pd.DataFrame(perf).to_csv(OUT/"per_field_class_counts.csv",index=False)
c.to_parquet(OUT/"classified_real.parquet",index=False)
u.to_parquet(OUT/"classified_unique.parquet",index=False)
medsep=float(np.nanmedian(matched.gaia_sep)) if len(matched) else None
json.dump(dict(roman=int(len(c)),matched_rows=int(len(matched)),unique=int(len(u)),median_sep_arcsec=medsep,
 classes={k:int(v) for k,v in u.xp_class.value_counts().items()},
 claimed_unique=int(u.claimed_unusual.sum()),
 hr_wd_unique=int(u.hr_wd_candidate.sum()),
 strong_hr_unique=int((u.hr_wd_candidate&(u.MG_plx>=10)&(u.gaia_bp_rp<=1.0)).sum()),
 logg_max=(float(np.nanmax(u.loc[u.xp_ok,"xp_logg"])) if u.xp_ok.any() else None)),
 open(OUT/"classify_summary.json","w"),indent=1)
print("median sep",medsep,"done")
