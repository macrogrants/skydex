import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Amendment-3 final C4 adjudication (see work RULES.md Amendment 3):
# native-stamp inspection of the 6 provisional D+C1+C5 finalists showed
# core/spike/wing domination, contrary to frozen C4 class-D text.
# Prior classes preserved (class_op05 from 05b, class_preA3 here).
import numpy as np, pandas as pd
OUT = "work/muse_smoothpfsc"
RECLASS = {
    "S3108": ("G", "native stamp core+spike dominated; same sky position is survivor S29375 (1.1as, higher S/N) classified G in overlapping coadd"),
    "S8050": ("H", "stamp dominated by masked bright neighbours and spike streaks; NED WISEA J173233.75+724121.2 at 13.0as"),
    "S11198": ("G", "stamp shows two compact bright cores; NED WISEA J173018.87+724546.0 at 11.5as"),
    "S11235": ("H", "peak at edge of large masked bright neighbour (wing leakage)"),
    "S12303": ("H", "peak at edge of large masked bright neighbour (wing leakage); NED SDSS J172913.25+724246.5 (G) at 11.7as"),
    "S13542": ("A", "bright vertical diffraction-spike streak through the peak dominates the stamp"),
}
pix = pd.read_csv(f"{OUT}/results/pixel_classifications.csv", dtype={"cell": str})
pix["class_preA3"] = pix["class_op"]
rows = []
for sid, (new, reason) in RECLASS.items():
    i = pix.index[pix.sid == sid]
    assert len(i) == 1 and pix.loc[i[0], "class_op"] == "D", (sid, pix.loc[i, "class_op"].tolist())
    pix.loc[i[0], "class_op"] = new
    r = pix.loc[i[0]]
    rows.append(dict(sid=sid, cell=r.cell, ra=r.ra, dec=r.dec, class_preA3="D", class_final=new, reason=reason))
pd.DataFrame(rows).to_csv(f"{OUT}/results/final_adjudication.csv", index=False)
pix.to_csv(f"{OUT}/results/pixel_classifications.csv", index=False)
if "is_extension" in pix.columns:
    pix[pix.is_extension == True].to_csv(f"{OUT}/results/pixel_classifications_extension.csv", index=False)
# regenerate final_candidates.csv under final classes (expected empty)
sf = pd.read_csv(f"{OUT}/results/second_filter.csv", dtype={"cell": str}) if os.path.exists(f"{OUT}/results/second_filter.csv") else pd.DataFrame()
cand = pix[(pix.class_op == "D") & (pix.C1_pass == True)].copy()
if len(sf) and len(cand):
    cand = cand.merge(sf[["sid", "second_sn_max3as", "C5_pass"]], on="sid", how="left")
    cand["C5_pass"] = cand["C5_pass"].fillna(False)
final = cand[(cand.C5_pass == True) & (cand.is_extension == True)] if len(cand) and "is_extension" in cand.columns else cand
final.to_csv(f"{OUT}/results/final_candidates.csv", index=False)
print("reclassified:", [(r["sid"], r["class_final"]) for r in rows])
print("final candidates after A3:", len(final))
print("extension classes now:", pix[pix.is_extension == True].class_op.value_counts().to_dict() if "is_extension" in pix.columns else pix.class_op.value_counts().to_dict())
