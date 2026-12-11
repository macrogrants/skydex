"""Select coherent eclipse detections from sb_tess_check output. Usage: sb_select.py TODO.csv CHECK.csv OUT.csv [SKYDEX_IDS.txt]"""
import sys, numpy as np, pandas as pd
todo, chk = pd.read_csv(sys.argv[1]), pd.read_csv(sys.argv[2])
c = chk[chk.status == "ok"].merge(todo[["source_id", "ra", "dec", "period", "eccentricity", "phot_g_mean_mag", "solution_type", "prob", "T_p", "T_s"]], on="source_id")
n6 = c.n6_p.fillna(0) + c.n6_s.fillna(0)
coh = (c.offstd_p < 0.15) | (c.offstd_s < 0.15)
single = (n6 >= 1) & (np.maximum(c.zmax_p.fillna(0), c.zmax_s.fillna(0)) > 12) & (c.z_bump_any < 0.5 * c.z_dip_any)
sel = c[((n6 >= 2) & coh) | single].copy()
ids = set(open(sys.argv[4]).read().split()) if len(sys.argv) > 4 else set()   # optional: IDs already in Skydex
sel["in_skydex"] = sel.source_id.astype(str).isin(ids) | sel.tic.astype("Int64").astype(str).isin(ids)
sel.sort_values("z_dip_any", ascending=False).to_csv(sys.argv[3], index=False)
print(len(c), "checked;", len(sel), "selected;", int(sel.in_skydex.sum()), "already in Skydex/open PRs")
