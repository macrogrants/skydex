"""Candidate list files from tiers_veto.csv: tier-1 rows that survive the vetoes (keep_am) for one channel and kind.
usage: 05b_make_cands.py <field> <T|F> <real|ctrl_scramble> <id-prefix> <out.csv> [--merge]
without --merge: one row per tier-1 entry, ordered by comparison then RA (as used for hltds1062);
with --merge: entries of the same sky position (0.3") found in several comparisons are merged, ordered by RA (as used for pfac1084)."""
import sys, numpy as np, pandas as pd
field, ch, kind, pre, outf = sys.argv[1:6]; merge = "--merge" in sys.argv
t = pd.read_csv("work/transients/%s/tiers_veto.csv" % field, low_memory=False)
r = t[(t.channel == ch) & (t.kind == kind) & (t.tier == 1) & t.keep_am].copy()
if not merge:
    r = r.sort_values(["comparison", "ra"] if ch == "T" else ["comparison", "sign", "ra"]).reset_index(drop=True); r["id"] = ["%s%02d" % (pre, i + 1) for i in range(len(r))]
    cols = ["id", "ra", "dec", "filters", "comparison", "kind"] + (["cls"] if ch == "T" else ["sign", "dmag"]); c = r[cols]
else:
    r = r.sort_values(["ra", "dec"]).reset_index(drop=True); gid = -np.ones(len(r), int); k = 0
    for i in range(len(r)):
        if gid[i] >= 0: continue
        d = 3600 * np.hypot((r.ra - r.ra[i]) * np.cos(np.radians(r.dec[i])), r.dec - r.dec[i]); gid[(d < 0.3) & (gid < 0)] = k; k += 1
    r["g"] = gid; rows = []
    for g, h in r.groupby("g"):
        rows.append(dict(id="%s%02d" % (pre, g + 1), ra=h.ra.mean(), dec=h.dec.mean(), filters=h.filters.iloc[0], comparison=h.comparison.iloc[0], kind=kind, cls=h.cls.iloc[0], all_comparisons=";".join(h.comparison),
                         d_gaia18=h.d_gaia18.min(), g_gaia18=h.g_gaia18.iloc[0], d_big=h.d_big.min(), dR_min=h.dR_min.min(), best_sn=h.best_sn.max()))
    c = pd.DataFrame(rows)
c.to_csv(outf, index=False); print(len(c), "candidates ->", outf)
