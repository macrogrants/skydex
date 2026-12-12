"""Per-target verdict table for ALL primary targets (K_UCD 177 + C_UCD 9).
Rules sec.8: per-object verdicts. Reads group_stats, verdicts, targets; parses
Gaia cone counts for passers from results/catalogue_checks.txt (corrected rerun).
Outputs: results/per_target_verdicts.csv; appends section to skydex tables.txt.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import numpy as np
import pandas as pd

ROOT = "."; OUT = f"{ROOT}/work/muse_browndwarfvar/results"
tg = pd.read_csv(f"{OUT}/targets.csv")
gs = pd.read_csv(f"{OUT}/group_stats.csv")
lc = pd.read_parquet(f"{OUT}/lightcurves_corr.parquet")
verd = pd.read_csv(f"{OUT}/verdicts.csv") if os.path.exists(f"{OUT}/verdicts.csv") else pd.DataFrame()
vmap = {}
if len(verd):
    for r in verd.itertuples():
        vmap[r.target_id] = r.verdict
gaia_n = {}
try:
    txt = open(f"{OUT}/catalogue_checks.txt").read().split("corrected Gaia form rerun")[-1]
    for line in txt.splitlines():
        if " GAIA10arcsec n=" in line:
            tid = line.split(" GAIA10arcsec")[0].strip()
            gaia_n[tid] = int(line.split("GAIA10arcsec n=")[1].split()[0])
except Exception as e:
    print("gaia parse failed", e)
rows = []
for _, t in tg[tg.tier.isin(["K_UCD", "C_UCD"])].iterrows():
    tid = t.target_id
    g = gs[gs.target_id == tid]
    pts = lc[lc.target_id == tid]
    prim_test_vis = 0; sec_test_vis = 0
    if len(g):
        testable = g[((g.group == "pooled") & (g.n >= 6)) | ((g.group != "pooled") & (g.n >= 4))]
        prim_test_vis = testable.groupby("visit").ngroups if len(testable) else 0
        st = g[g.n >= 2]
        sec_test_vis = st.groupby("visit").ngroups if len(st) else 0
    if tid in vmap:
        verdict = vmap[tid]
    elif sec_test_vis == 0:
        verdict = "UNTESTABLE_NO_GROUP_NGE2"
    else:
        verdict = "NO_PASS"
    rows.append(dict(target_id=tid, tier=t.target_id and t.tier, name=t["name"], ra=t.ra, dec=t.dec,
                     source=t.source, n_points=len(pts), n_visits=int(pts.visit.nunique()) if len(pts) else 0,
                     primary_testable_visits=int(prim_test_vis), sec_testable_visits=int(sec_test_vis),
                     primary_pass_visits=";".join(map(str, sorted(set(g[g.primary_pass].visit.astype(int))))) if len(g) else "",
                     secondary_pass_visits=";".join(map(str, sorted(set(g[g.secondary_pass].visit.astype(int))))) if len(g) else "",
                     verdict=verdict,
                     gaia_cone10_n=gaia_n.get(tid, ""), simbad="not checked (TAP control failed, 404)", vsx="not checked"))
df = pd.DataFrame(rows)
df.to_csv(f"{OUT}/per_target_verdicts.csv", index=False)
print(df.groupby(["tier", "verdict"]).size().to_string())
print("rows", len(df))
# append to skydex tables bundle
EID = "roman-ucd-candidate-within-visit-variability-search-limits"
tp = f"{ROOT}/skydex/muse_browndwarfvar/{EID}/tables.txt"
with open(tp, "a") as fh:
    fh.write("\n### per_target_verdicts.csv (all 186 primary targets)\n")
    fh.write(df.to_string(index=False) + "\n")
print("appended to", tp)
