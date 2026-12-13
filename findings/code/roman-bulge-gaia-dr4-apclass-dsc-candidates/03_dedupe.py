import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd, pathlib, sys, json
sys.path.insert(0, "code/muse_bulgeapclass")
from aplib import OUT, XP
from scipy.spatial import cKDTree
def sph(ra, dec):
    r = np.radians(np.asarray(ra, float)); d = np.radians(np.asarray(dec, float))
    return np.c_[np.cos(d) * np.cos(r), np.cos(d) * np.sin(r), np.sin(d)]
def hits2as(cand_ra, cand_dec, ref_ra, ref_dec):
    if len(ref_ra) == 0: return np.zeros(len(cand_ra), bool), np.full(len(cand_ra), np.inf)
    tree = cKDTree(sph(ref_ra, ref_dec))
    dist, _ = tree.query(sph(cand_ra, cand_dec), k=1)
    sep = dist * 206265.0
    return sep < 2.0, sep
if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    u = pd.read_parquet(OUT / "matched_unique_dsc.parquet")
    cand = u[(u.tier.isin(["HIGH-QSO", "HIGH-GALAXY"])) & (u.sep_lt1)].copy().reset_index(drop=True)
    print("HIGH sep<1 catalogue candidates:", len(cand), cand.tier.value_counts().to_dict(), flush=True)
    lists = {}
    note = {}
    try:
        x = pd.read_parquet(XP / "classified_unique.parquet")
        q = x[x.claimed_unusual == True]  # noqa: E712
        lists["xp_claimed"] = (q.ra.values, q.dec.values); note["xp_claimed"] = f"n={len(q)}"
    except Exception as e:
        note["xp_claimed"] = f"NOT_CHECKED-STRUCTURE ({e!r})"
    try:
        x = pd.read_parquet(XP / "classified_unique_dedupe.parquet")
        q = x[x.overlap_any_prior == True]  # noqa: E712
        lists["xp_overlap_any_prior"] = (q.ra.values, q.dec.values); note["xp_overlap_any_prior"] = f"n={len(q)}"
    except Exception as e:
        note["xp_overlap_any_prior"] = f"NOT_CHECKED-STRUCTURE ({e!r})"
    try:
        q = pd.read_csv("work/bulge2/known_variables.csv")
        lists["bulge2_known_variables"] = (q.ra.values.astype(float), q.dec.values.astype(float)); note["bulge2_known_variables"] = f"n={len(q)}"
    except Exception as e:
        note["bulge2_known_variables"] = f"NOT_CHECKED-STRUCTURE ({e!r})"
    for name, f in [("bulgepm_tier1_simbad", "work/muse_gaiadr4bulgepm/tables/candidates_tier1_simbad.csv"),
                    ("bulgepm_tier1_skydex", "work/muse_gaiadr4bulgepm/tables/tier1_for_skydex.csv")]:
        try:
            q = pd.read_csv(f)
            lists[name] = (q.ra.values.astype(float), q.dec.values.astype(float)); note[name] = f"n={len(q)} file={f}"
        except Exception as e:
            note[name] = f"NOT_CHECKED-STRUCTURE ({e!r})"
    import glob
    bn = sorted(glob.glob("work/muse_gaiadr4bulgenew/tables/*.csv") + glob.glob("work/muse_gaiadr4bulgenew/results/*.csv"))
    usable = []
    for f in bn:
        try:
            q = pd.read_csv(f, nrows=1)
            if "ra" in q.columns and "dec" in q.columns: usable.append(f)
        except Exception: pass
    if usable:
        ras, decs = [], []
        for f in usable:
            q = pd.read_csv(f); ras.append(q.ra.values.astype(float)); decs.append(q.dec.values.astype(float))
        lists["bulgenew_tables"] = (np.concatenate(ras), np.concatenate(decs)); note["bulgenew_tables"] = f"files={usable}"
    else:
        note["bulgenew_tables"] = "NOT_CHECKED-STRUCTURE (no bulgenew candidate table with ra/dec on disk)"
    outside = np.ones(len(cand), bool)
    for name, (ra, dec) in lists.items():
        h, sep = hits2as(cand.ra.values, cand.dec.values, ra, dec)
        cand[f"hit_{name}"] = h; cand[f"sep_{name}"] = sep
        outside &= ~h
        print(name, note[name], "hits", int(h.sum()), flush=True)
    cand["outside_prior"] = outside
    for name in note:
        if f"hit_{name}" not in cand.columns:
            cand[f"hit_{name}"] = False; cand[f"sep_{name}"] = np.nan
    cand["catalogue_headline_eligible"] = cand["outside_prior"]
    cand.to_csv(OUT / "headline_candidates.csv", index=False)
    json.dump(note, open(OUT / "dedupe_notes.json", "w"), indent=1)
    print("outside prior:", int(outside.sum()), "of", len(cand), flush=True)
    print("done03", flush=True)
