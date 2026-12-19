"""Replace render-failed TOP targets by the next ranked parent sources (frozen rule).
Patches top20_<prog>.csv in place (same row slot, so blind codes are preserved on
regeneration) and records replacements.csv. usage: 07_replace.py <prog> <code> [<code> ...]"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd

def sep(ra1, dec1, ra2, dec2):
    return 3600 * np.hypot((np.asarray(ra1) - np.asarray(ra2)) * np.cos(np.radians(dec1)), np.asarray(dec1) - np.asarray(dec2))

prog = sys.argv[1]; codes = sys.argv[2:]
T = pd.read_csv("work/muse_shellgal/targets.csv")
P = pd.read_parquet("work/muse_shellgal/parent_%s.parquet" % prog).sort_values("rank")
top = pd.read_csv("work/muse_shellgal/top20_%s.csv" % prog)
keep_ra = T[~T.code.isin(codes)]
all_ra, all_dec = T.ra.values, T.dec.values
rows = []
for code in codes:
    trow = T[T.code == code].iloc[0]
    used_ra, used_dec = all_ra, all_dec
    extra_ra = [r["repl_ra"] for r in rows]; extra_dec = [r["repl_dec"] for r in rows]
    cand = None
    for _, r in P.iterrows():
        if np.min(sep(r.ra, r.dec, used_ra, used_dec)) <= 2.0: continue
        if extra_ra and np.min(sep(r.ra, r.dec, np.array(extra_ra), np.array(extra_dec))) <= 2.0: continue
        cand = r; break
    assert cand is not None, code
    # top20 row slot: row whose ra/dec/rank match failed target
    slot = top[(np.isclose(top.ra, float(trow.ra))) & (np.isclose(top.dec, float(trow.dec)))]
    assert len(slot) == 1, (code, len(slot))
    si = slot.index[0]
    for c in top.columns:
        if c in cand.index:
            top.loc[si, c] = cand[c]
    rec = dict(code=code, prog=prog, failed_ra=float(trow.ra), failed_dec=float(trow.dec),
               failed_rank=int(trow["rank"]) if "rank" in trow else np.nan,
               repl_ra=float(cand.ra), repl_dec=float(cand.dec), repl_rank=int(cand["rank"]),
               repl_m158=float(cand.m158), date="2026-12-13")
    rows.append(rec); print(rec, flush=True)
top.to_csv("work/muse_shellgal/top20_%s.csv" % prog, index=False)
R = pd.DataFrame(rows)
if os.path.exists("work/muse_shellgal/replacements.csv"):
    R = pd.concat([pd.read_csv("work/muse_shellgal/replacements.csv"), R], ignore_index=True)
R.to_csv("work/muse_shellgal/replacements.csv", index=False)
print("patched top20_%s.csv" % prog)
