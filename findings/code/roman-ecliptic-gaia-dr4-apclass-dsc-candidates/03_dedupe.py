import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd, pathlib, sys, json, glob, datetime
sys.path.insert(0, "code/muse_gaiadr4eclipticapclass")
from aplib import OUT, XP, pick, sph
from scipy.spatial import cKDTree

def hits2as(cra, cdec, rra, rdec):
    if len(rra) == 0:
        return np.zeros(len(cra), bool), np.full(len(cra), np.inf)
    tree = cKDTree(sph(rra, rdec))
    dist, _ = tree.query(sph(cra, cdec), k=1)
    sep = dist * 206265.0
    return sep < 2.0, sep

def idset(df):
    for c in ("gaia_source_id", "source_id", "gaia_id"):
        if c in df.columns:
            return set(df[c].astype(str))
    return set()

def poscols(df):
    if "ra" in df.columns and "dec" in df.columns:
        return (pd.to_numeric(df["ra"], errors="coerce").values,
                pd.to_numeric(df["dec"], errors="coerce").values)
    return None

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    u = pd.read_parquet(OUT / "matched_unique_dsc.parquet")
    cand = u[(u.tier.isin(["HIGH-QSO", "HIGH-GALAXY"])) & (u.sep_lt1)].copy().reset_index(drop=True)
    print("HIGH sep<1 catalogue candidates:", len(cand), cand.tier.value_counts().to_dict(), flush=True)
    cand_ids = set(cand.gaia_source_id.astype(str))
    lists = {}   # name -> (ra,dec or None, idset, note)
    def add(name, df, note):
        pc = poscols(df)
        lists[name] = ((pc[0], pc[1]) if pc else (None, None), idset(df), note)
    try:
        q = pd.read_csv(XP / "pixel_verdicts.csv", dtype={"gaia_source_id": str})
        add("xp_pixel_pass", q[q.pixel_pass == True], f"n={int((q.pixel_pass==True).sum())} file=pixel_verdicts.csv")  # noqa: E712
    except Exception as e:
        lists["xp_pixel_pass"] = ((None, None), set(), f"NOT_CHECKED-STRUCTURE ({e!r})")
    try:
        x = pd.read_parquet(XP / "classified_unique.parquet")
        add("xp_claimed", x[x.claimed_unusual == True], f"n={int((x.claimed_unusual==True).sum())}")  # noqa: E712
    except Exception as e:
        lists["xp_claimed"] = ((None, None), set(), f"NOT_CHECKED-STRUCTURE ({e!r})")
    try:
        x = pd.read_parquet(XP / "classified_unique_dedupe.parquet")
        add("xp_overlap_any_prior", x[x.overlap_any_prior == True], f"n={int((x.overlap_any_prior==True).sum())}")  # noqa: E712
    except Exception as e:
        lists["xp_overlap_any_prior"] = ((None, None), set(), f"NOT_CHECKED-STRUCTURE ({e!r})")
    try:
        q = pd.read_csv("work/muse_gaiadr4ecliptic/headline_shortlist.csv", dtype={"source_id": str, "gaia_source_id": str})
        add("ecliptic_headline", q, f"n={len(q)}")
    except Exception as e:
        lists["ecliptic_headline"] = ((None, None), set(), f"NOT_CHECKED-STRUCTURE ({e!r})")
    # concurrent siblings: inventory whatever headline/novelty/unknown csvs exist at runtime
    for name, root in [("eclipticqso_headline", "work/muse_gaiadr4eclipticqso"),
                       ("eclipticspec_headline", "work/muse_gaiadr4eclipticspec")]:
        files = [f for f in glob.glob(root + "/**/*.csv", recursive=True)
                 if any(k in pathlib.Path(f).name.lower() for k in ("headline", "novelty", "unknown"))]
        ids, ras, decs, used = set(), [], [], []
        for f in files:
            try:
                q = pd.read_csv(f, dtype={"source_id": str, "gaia_source_id": str})
                pc = poscols(q)
                if pc is None and not idset(q):
                    continue
                used.append(f); ids |= idset(q)
                if pc: ras.append(pc[0]); decs.append(pc[1])
            except Exception:
                pass
        if used:
            rr = (np.concatenate(ras), np.concatenate(decs)) if ras else (None, None)
            lists[name] = (rr, ids, f"runtime {datetime.datetime.now(datetime.timezone.utc).isoformat()} files={used}")
        else:
            lists[name] = ((None, None), set(),
                           f"NOT_PRESENT_AT_RUNTIME ({root}: no headline/novelty/unknown csv with ra/dec or ids at "
                           f"{datetime.datetime.now(datetime.timezone.utc).isoformat()}; coordinator rechecks final sibling tables)")
    outside = np.ones(len(cand), bool); notes = {}
    for name, ((ra, dec), ids, note) in lists.items():
        hpos = np.zeros(len(cand), bool); sep = np.full(len(cand), np.inf)
        if ra is not None and len(ra):
            hpos, sep = hits2as(cand.ra.values, cand.dec.values, ra, dec)
        hid = cand.gaia_source_id.astype(str).isin(ids).values if ids else np.zeros(len(cand), bool)
        h = hpos | hid
        cand[f"hit_{name}"] = h; cand[f"sep_{name}"] = sep; cand[f"idhit_{name}"] = hid
        outside &= ~h; notes[name] = note + f" poshits={int(hpos.sum())} idhits={int(hid.sum())}"
        print(name, notes[name], "hits", int(h.sum()), flush=True)
    cand["outside_prior"] = outside
    cand["catalogue_headline_eligible"] = cand["outside_prior"]
    cand.to_csv(OUT / "headline_candidates.csv", index=False)
    json.dump(notes, open(OUT / "dedupe_notes.json", "w"), indent=1)
    print("outside prior:", int(outside.sum()), "of", len(cand), flush=True)
    print("done03", flush=True)
