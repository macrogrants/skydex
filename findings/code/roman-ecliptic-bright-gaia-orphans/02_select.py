import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree

OUT = "work/muse_eclipticorphan"
log = open(f"{OUT}/select_log.txt", "w")
def logmsg(s):
    print(s, flush=True); log.write(str(s) + "\n"); log.flush()

A = pd.read_parquet(f"{OUT}/parents_match.parquet")
logmsg(f"parents={len(A)} columns={list(A.columns)}")

# eclipticpm 4 headline positions (PR1351) dedupe by <=2 arcsec, per-field tangent approx
absent = pd.read_csv("work/muse_eclipticpm/disposition_absent.csv")
known4 = absent[absent.headline.astype(str).str.lower().isin(["true", "1"])]
logmsg(f"eclipticpm headline4 rows={len(known4)} ids={known4.id.tolist() if len(known4) else []}")
def sep_to(ra, dec, ra2, dec2):
    dra = (np.asarray(ra, float) - np.asarray(ra2, float) + 180) % 360 - 180
    return np.hypot(dra * np.cos(np.radians(dec2)) * 3600, (np.asarray(dec, float) - np.asarray(dec2, float)) * 3600)
A["eclipticpm_known_sep"] = np.inf
if len(known4):
    d = sep_to(A.ra.values, A.dec.values, 0, 0)  # placeholder overwritten below
    # pairwise min (4 points)
    ds = []
    for _, r in known4.iterrows():
        ds.append(sep_to(A.ra.values, A.dec.values, float(r.ra), float(r.dec)))
    A["eclipticpm_known_sep"] = np.min(np.vstack(ds), axis=0)
A["eclipticpm_known"] = A.eclipticpm_known_sep.values <= 2.0

# PR1365 headline-16 positions contradiction check (<=2" would flag)
try:
    short = pd.read_csv("work/muse_gaiadr4ecliptic/headline_shortlist.csv")
    unk = short[short.verdict.astype(str).str.startswith("UNKNOWN")] if "verdict" in short else pd.DataFrame()
    logmsg(f"PR1365 shortlist rows={len(short)} UNKNOWN rows={len(unk)}")
    if len(unk) and "roman_ra" in unk:
        ds = [sep_to(A.ra.values, A.dec.values, float(r.roman_ra), float(r.roman_dec)) for _, r in unk.iterrows()]
        A["pr1365_unknown_sep"] = np.min(np.vstack(ds), axis=0)
    else:
        A["pr1365_unknown_sep"] = np.inf
except Exception as e:
    A["pr1365_unknown_sep"] = np.inf
    logmsg(f"PR1365 check failed {e!r}")

# RomanPM flags (p04)
A["romanpm_match"] = False
A["roman_mover"] = False
m04 = A.field.values == "s1020_p04"
if m04.sum():
    sep3 = np.where(np.isfinite(A.romanpm_dr3cat_sep.values), A.romanpm_dr3cat_sep.values, np.inf)
    sep4 = np.where(np.isfinite(A.romanpm_dr4cat_sep.values), A.romanpm_dr4cat_sep.values, np.inf)
    A.loc[m04, "romanpm_match"] = ((sep3 <= 1.0) | (sep4 <= 1.0))[m04]
    A.loc[m04, "roman_mover"] = ((A.romanpm_S.values >= 6.0) & (A.romanpm_mu.values >= 250.0))[m04]

bright = A.stratum.values != "FAINT"
orph = A.orphan_primary.values.astype(bool)
fails = []
def failmask(name, cond):
    fails.append((name, int((cond & bright & orph).sum())))
    return cond
g2 = failmask("G2_near_gaia_le2", A.d_prop_min.values <= 2.0)
g3a = failmask("G3_pm_suspect", A.pm_suspect.values.astype(bool))
g3b = failmask("G3_twoparam_near", A.twoparam_near.values.astype(bool))
g4 = failmask("G4_nn_lt2", A.nn_arcsec.values < 2.0)
g5a = failmask("G5_mover_tracklet_candfin", A.mover_excluded.values.astype(bool))
g5b = failmask("G5_eclipticpm_known", A.eclipticpm_known.values.astype(bool))
g5c = failmask("G5_romanpm_match", A.romanpm_match.values.astype(bool))
g5d = failmask("G5_roman_mover_p04", A.roman_mover.values.astype(bool))
inelig = g2 | g3a | g3b | g4 | g5a | g5b | g5c | g5d
eligible = bright & orph & (~inelig)
logmsg(f"bright={int(bright.sum())} bright_orphans={int((bright&orph).sum())} eligible={int(eligible.sum())}")
for n, c in fails:
    logmsg(f"fail {n}: {c} (among bright orphans, overlapping)")
logmsg(f"eligible by stratum: {A.loc[eligible,'stratum'].value_counts().to_dict()}")
logmsg(f"eligible by field top: {A.loc[eligible,'field'].value_counts().head(8).to_dict()}")
logmsg(f"eclipticpm_known among bright orphans: {int((A.eclipticpm_known.values & bright & orph).sum())}")
logmsg(f"pr1365_unknown <=2as among bright orphans: {int(((A.pr1365_unknown_sep.values<=2.0) & bright & orph).sum())}")

E = A.loc[eligible].copy()
E = E.sort_values(["best_ab", "field", "rid"], kind="mergesort").reset_index(drop=True)
E["rank_bright"] = np.arange(1, len(E) + 1)
finalists = E.head(40).copy()
finalists.to_csv(f"{OUT}/finalists.csv", index=False)
E.to_csv(f"{OUT}/eligible_orphans.csv", index=False)
logmsg(f"finalists cap40: strata={finalists.stratum.value_counts().to_dict()} fields={finalists.field.value_counts().to_dict()}")
logmsg(f"finalist best_ab range {finalists.best_ab.min():.2f}..{finalists.best_ab.max():.2f}")
print(finalists[["field","prog","rid","ra","dec","best_ab","best_filt","stratum","ndet","nn_arcsec","d_prop_min","d_cat_min","tracklet_sep","romanpm_status"]].to_string())
# counts table for entry
rows = []
for strat in ["S1", "S2", "S3", "S4", "FAINT"]:
    ms = A.stratum.values == strat
    rows.append(dict(stratum=strat, n_parents=int(ms.sum()),
                     n_orphan1=int((A.orphan_primary.values[ms]).sum()),
                     n_orphan05=int((A.orphan_05.values[ms]).sum()),
                     n_orphan20=int((A.orphan_20.values[ms]).sum()),
                     n_eligible=int((eligible & ms).sum()),
                     n_mover_excl_brightorph=int((A.mover_excluded.values[ms] & A.orphan_primary.values[ms]).sum()) if strat != "FAINT" else np.nan))
pd.DataFrame(rows).to_csv(f"{OUT}/select_counts.csv", index=False)
logmsg("SELECT DONE")
