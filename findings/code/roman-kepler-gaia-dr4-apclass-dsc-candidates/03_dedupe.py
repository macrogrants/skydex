import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# H7 prior-selection dedupe (frozen RULES.md) + Skydex 5arcsec gate on the
# H1-H6 pool. Lists read-only; hits exclude from headline (labelled per list).
import sys, json, subprocess, glob
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
import pandas as pd, numpy as np
from common import ROOT, WORK, stamp, sep_as

lines = []
def log(m):
    lines.append(str(m)); print(m, flush=True)

log(f"03_dedupe {stamp()} UTC")
pool_p = os.path.join(WORK, "headline_pool_pre.csv")
if os.path.exists(os.path.join(WORK, "NOT_CHECKED.txt")) or not os.path.exists(pool_p):
    log("NOT CHECKED path: pool_pre empty")
    pd.DataFrame().to_csv(os.path.join(WORK, "pool_pre.csv"), index=False)
    json.dump(dict(not_checked=True), open(os.path.join(WORK, "dedupe_summary.json"), "w"), indent=1)
    print("DONE03_NOT_CHECKED"); sys.exit(0)

P = pd.read_csv(pool_p, dtype={"source_id": str})
log(f"H1-H6 pool n={len(P)}")
P["dedupe_kepleragn"] = False; P["dedupe_kepxp4"] = False; P["dedupe_kepgaia4new"] = False
P["dedupe_kepqso_scan"] = ""; P["skydex_hit5"] = False

def idset_from_csv(path, idcol_candidates):
    if not os.path.exists(path):
        log(f"list absent: {path}"); return None
    try:
        d = pd.read_csv(path, dtype=str)
    except Exception as e:
        log(f"list unreadable {path}: {e!r} -> NOT_CHECKED-STRUCTURE"); return None
    cols = [c.lower() for c in d.columns]
    for cand in idcol_candidates:
        if cand in cols:
            j = cols.index(cand)
            s = set(str(x).split(".")[0] for x in d.iloc[:, j].dropna())
            log(f"list {os.path.basename(path)} id col={d.columns[j]} n={len(s)}")
            return s
    log(f"list {path} cols={list(d.columns)} no id col -> NOT_CHECKED-STRUCTURE")
    return set()

s1 = idset_from_csv(os.path.join(ROOT, "work/muse_kepleragn/unknowns_pre_simbad.csv"),
                    ["source_id", "gaia_source_id"])
if s1:
    P["dedupe_kepleragn"] = P.source_id.isin(s1)
    log(f"kepleragn unknowns hits={int(P.dedupe_kepleragn.sum())}")

try:
    U = pd.read_parquet(os.path.join(ROOT, "work/muse_kepxp4/classified_unique_gaia.parquet"),
                        columns=["gaia_source_id", "claimed_unusual"])
    s2 = set(U.loc[U.claimed_unusual.fillna(False), "gaia_source_id"].astype("int64").astype(str))
    P["dedupe_kepxp4"] = P.source_id.isin(s2)
    log(f"kepxp4 claimed_unusual ids={len(s2)} hits={int(P.dedupe_kepxp4.sum())}")
except Exception as e:
    log(f"kepxp4 dedupe list NOT_CHECKED-STRUCTURE {e!r}")

try:
    NC = pd.read_csv(os.path.join(ROOT, "work/muse_kepgaia4new/new_candidates.csv"), dtype=str)
    cols = [c.lower() for c in NC.columns]
    idcol = next((c for c in ["gaia_source_id", "source_id", "dr4_id"] if c in cols), None)
    if idcol:
        j = cols.index(idcol); s3 = set(str(x).split(".")[0] for x in NC.iloc[:, j].dropna())
        P["dedupe_kepgaia4new"] = P.source_id.isin(s3)
        log(f"kepgaia4new new_candidates id col={NC.columns[j]} hits={int(P.dedupe_kepgaia4new.sum())}")
    elif "ra" in cols and "dec" in cols:
        ra = pd.to_numeric(NC.iloc[:, cols.index("ra")], errors="coerce").values
        dec = pd.to_numeric(NC.iloc[:, cols.index("dec")], errors="coerce").values
        hits = []
        for _, r in P.iterrows():
            hits.append(bool(np.nanmin(sep_as(r.ra, r.dec, ra, dec)) <= 2.0) if len(ra) else False)
        P["dedupe_kepgaia4new"] = hits
        log(f"kepgaia4new 2as-position hits={int(P.dedupe_kepgaia4new.sum())}")
    else:
        log(f"kepgaia4new new_candidates NOT_CHECKED-STRUCTURE cols={list(NC.columns)}")
except Exception as e:
    log(f"kepgaia4new dedupe NOT_CHECKED-STRUCTURE {e!r}")

# kepqso scan at runtime (frozen H7 iv): any headline/pool/unknown id files then on disk
scan_hits = set(); scanned = []
for pat in ["work/muse_gaiadr4kepqso/unknowns_final.csv", "work/muse_gaiadr4kepqso/headline*.csv",
            "work/muse_gaiadr4kepqso/*pool*.csv", "work/muse_gaiadr4kepqso/results/*.csv"]:
    for path in sorted(glob.glob(os.path.join(ROOT, pat))):
        scanned.append(os.path.relpath(path, ROOT))
        try:
            d = pd.read_csv(path, dtype=str)
            cols = [c.lower() for c in d.columns]
            idcol = next((c for c in ["source_id", "gaia_source_id"] if c in cols), None)
            if idcol:
                j = cols.index(idcol)
                scan_hits |= set(str(x).split(".")[0] for x in d.iloc[:, j].dropna())
        except Exception as e:
            log(f"kepqso scan file unreadable {path}: {e!r}")
P["dedupe_kepqso_scan"] = P.source_id.isin(scan_hits)
log(f"kepqso scan files={scanned} ids={len(scan_hits)} hits={int(P.dedupe_kepqso_scan.sum())}")

# Skydex 5arcsec (index as found, no rebuild)
if len(P):
    inp = P[["source_id", "ra", "dec"]].copy()
    inp.to_csv(os.path.join(WORK, "skydex_in.csv"), index=False)
    try:
        out_csv = os.path.join(WORK, "skydex_matches.csv")
        cp = subprocess.run([sys.executable, "code/skydex/match.py", "--csv",
                             os.path.join(WORK, "skydex_in.csv"),
                             "--ra-col", "ra", "--dec-col", "dec", "--id-col", "source_id",
                             "--radius", "5", "--out", out_csv],
                            capture_output=True, text=True, timeout=600)
        open(os.path.join(WORK, "skydex_match.txt"), "w").write(cp.stdout + cp.stderr)
        log(f"skydex match.py rc={cp.returncode} out_lines={len((cp.stdout+cp.stderr).splitlines())}")
        if cp.returncode == 0 and os.path.exists(out_csv):
            sm = pd.read_csv(out_csv, dtype=str)
            if len(sm) and "query" in sm.columns:
                hit_ids = set(str(x).split(".")[0] for x in sm["query"])
                P["skydex_hit5"] = P.source_id.isin(hit_ids)
                log(f"skydex <=5as hits={int(P.skydex_hit5.sum())} ids={sorted(hit_ids)[:10]}")
    except Exception as e:
        log(f"skydex match.py FAILED {e!r} -> Skydex NOT CHECKED (rows cannot headline)")

P["dedupe_any"] = (P.dedupe_kepleragn | P.dedupe_kepxp4 | P.dedupe_kepgaia4new |
                   P.dedupe_kepqso_scan.astype(bool) | P.skydex_hit5)
pre = P[~P.dedupe_any].copy()
pre = pre.sort_values(["tier_prob", "gaia_sep", "source_id"], ascending=[False, True, True])
pre.to_csv(os.path.join(WORK, "pool_pre.csv"), index=False)
log(f"pool_pre (H1-H7) n={len(pre)} of {len(P)}; excluded dedupe={int(P.dedupe_any.sum())}")
json.dump(dict(stamp=stamp(), pool_h1h6=int(len(P)), pool_pre=int(len(pre)),
               dedupe_kepleragn=int(P.dedupe_kepleragn.sum()), dedupe_kepxp4=int(P.dedupe_kepxp4.sum()),
               dedupe_kepgaia4new=int(P.dedupe_kepgaia4new.sum()), dedupe_kepqso=int(P.dedupe_kepqso_scan.sum()),
               skydex5=int(P.skydex_hit5.sum()), kepqso_files=scanned),
          open(os.path.join(WORK, "dedupe_summary.json"), "w"), indent=1)
open(os.path.join(WORK, "03_dedupe.log"), "w").write("\n".join(lines) + "\n")
print("DONE03")
