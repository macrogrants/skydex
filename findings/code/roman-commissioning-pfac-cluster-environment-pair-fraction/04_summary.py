import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, json
F=pd.read_csv("work/muse_clusterpairs/env_fractions.csv")
D=pd.read_csv("work/muse_clusterpairs/diag_perenv.csv")
O=pd.read_csv("work/muse_clusterpairs/offset_apertures.csv")
S1061=json.load(open("work/muse_clusterpairs/secondary1061.json"))
plant=json.load(open("work/muse_clusterpairs/planted.json"))
lines=[]
lines.append("MUSE_CLUSTERPAIRS SUMMARY (2026-12-12) - PFAC 1084 primary, P21 deduped headline")
for t in ["P21","P22"]:
    lines.append(f"== {t} ==")
    sub=F[F.tier==t]
    for r in sub.itertuples():
        lines.append(f"{r.env}: N={r.Ngal} pairs={r.primary_pairs} pairs/gal={r.pairs_per_gal:.3f}+/-{r.pairs_per_gal_err:.3f} involved_frac={r.involved_frac:.3f} C1env={r.C1env_mean:.1f}+/-{r.C1env_sd:.2f} excess={r.C1env_excess:.1f} sigma={r.C1env_sigma} C1glob={r.C1glob_mean:.1f} C2a={r.C2a_mean:.1f} excess95up={r.excess95_upper:.1f}")
    core=sub[sub.env=="CORE"].iloc[0]; fld=sub[sub.env=="FIELD"].iloc[0]
    diff=core.pairs_per_gal-fld.pairs_per_gal; err=np.hypot(core.pairs_per_gal_err,fld.pairs_per_gal_err)
    lines.append(f"RAW core-field pairs/gal diff={diff:.3f}+/-{err:.3f} ({diff/err:.1f} sigma Poisson only; density+shared-z driven, C1env excess is the z test)")
lines.append("== per-env diagnostics P21 ==")
lines.append(D.to_string(index=False))
lines.append("== offset apertures P21 (retained, Ngal>0) ==")
oo=O[(O.tier=="P21")&(O.retained)&(O.Ngal>0)]
lines.append(oo.to_string(index=False))
if len(oo): lines.append(f"pooled offset pairs/gal={oo.pairs.sum()}/{oo.Ngal.sum()}={oo.pairs.sum()/oo.Ngal.sum():.3f} (apertures include off-footprint empty discs dropped from pooled; one aperture lies ~610as from cluster0 centre, see text)")
lines.append(f"planted pairs recovered {plant["planted_recovered"]}/{plant["planted_N"]}")
lines.append("== Secondary B 1061 angular-only (projection only) ==")
lines.append(json.dumps(S1061,indent=1))
lines.append("1061 offsets at +/-3600as contain 0 galaxies: footprint extent ~4460x3640 arcsec, offset control infeasible; core vs field is within-footprint radial only.")
lines.append("KEY CAVEAT: in P21 every spatial 1.5-20as pair passes the dz+rproj cuts in CORE/NEAR/FIELD (31/31,56/56,129/129) and 134/136 in MID; z_phot medians per env are 0.290-0.294 (IQR ~0.25-0.32) vs tolerance dz<=0.22. Permuting z therefore almost never changes pass/fail (C1 sd 0-0.9). The photo-z pair test has essentially no discriminating power in this field/tier; raw env differences are spatial-density differences.")
open("work/muse_clusterpairs/summary.txt","w").write("\n".join(lines)+"\n")
print("\n".join(lines))
