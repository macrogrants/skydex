import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd, pathlib, sys, json, glob
sys.path.insert(0, "code/muse_gaiadr41007apclass")
from aplib import OUT, SIB, sph
from scipy.spatial import cKDTree
def hits2as(cand_ra, cand_dec, ref_ra, ref_dec):
    if len(ref_ra) == 0: return np.zeros(len(cand_ra), bool), np.full(len(cand_ra), np.inf)
    tree = cKDTree(sph(ref_ra, ref_dec))
    dist, _ = tree.query(sph(cand_ra, cand_dec), k=1)
    sep = dist * 206265.0
    return sep < 2.0, sep
def radec(df):
    for a, b in [("ra","dec"),("ra_deg","dec_deg"),("RA","Dec"),("gaia_ra","gaia_dec"),("ra_psf","dec_psf")]:
        if a in df.columns and b in df.columns:
            return df[a].values.astype(float), df[b].values.astype(float)
    return None
if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    u = pd.read_parquet(OUT / "matched_unique_dsc.parquet")
    cand = u[(u.tier.isin(["HIGH-QSO", "HIGH-GALAXY"])) & (u.sep_lt1)].copy().reset_index(drop=True)
    print("HIGH sep<1 catalogue candidates:", len(cand), cand.tier.value_counts().to_dict(), flush=True)
    lists = {}; note = {}
    def add(name, df, note_s):
        rd = radec(df) if df is not None else None
        if rd is None: note[name] = "NOT_CHECKED-STRUCTURE (no ra/dec) " + note_s
        else:
            lists[name] = rd; note[name] = f"n={len(df)} " + note_s
    # Amendment A4: closeout_unique_noapxp.parquet is the sibling XP closeout
    # parent-set diagnostic (all 21453 real-matched unique sources lacking an
    # AP-XP row), not a prior selection; using it as a dedupe list makes H4
    # unsatisfiable by construction. Excluded, with the note recorded here.
    note["xp1007_closeout_noapxp"] = ("EXCLUDED per Amendment A4 (parent-set diagnostic, n=21453 = all real-matched "
                                     "unique; not a prior selection) file=closeout_unique_noapxp.parquet")
    try:
        x = pd.read_parquet(SIB / "classified_unique_dedupe.parquet")
        q = x[x.overlap_any_prior == True]  # noqa: E712
        add("xp1007_overlap_any_prior", q, "classified_unique_dedupe.parquet overlap subset")
    except Exception as e: note["xp1007_overlap_any_prior"] = f"NOT_CHECKED-STRUCTURE ({e!r})"
    for name, pat in [("orphan1007_tables", "work/muse_1007orphan/*.csv"),
                      ("nss1007_tables", "work/muse_1007nss/*.csv")]:
        ras, decs, files = [], [], []
        for f in sorted(glob.glob(pat)):
            try:
                q = pd.read_csv(f); rd = radec(q)
            except Exception: continue
            if rd is not None and len(q) and np.isfinite(rd[0]).sum() > 0:
                ras.append(rd[0]); decs.append(rd[1]); files.append(pathlib.Path(f).name)
        if files:
            lists[name] = (np.concatenate(ras), np.concatenate(decs)); note[name] = f"files={files}"
        else:
            note[name] = "NOT_CHECKED-STRUCTURE (no table with ra/dec under " + pat + ")"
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
    print("done04", flush=True)
