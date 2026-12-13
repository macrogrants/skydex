"""D11: side-by-side comparison of the parent entry's two-date links (roman-1020-kbo-candidates, section "Two-date links" and
two_date_links.csv, added there 2026-12-12) with this project's independent fits (D3/D7, rules RULES_D_2026-12-12.txt).
Nothing is fitted here. Reads: the parent's two_date_links.csv; work/satellite/D/fits/*.json (best fits); work/satellite/D/ranges/
*_grid.csv (grid nodes of D7: our own first-date positions, tag real_*, and the parent's first-date positions, tag parentpos_*);
the obs tables of D0 (our tracks) and D10 (same exposures, parent's positions).
usage: D11_parent_compare.py -> work/satellite/D/D11_parent_compare.txt, D11_parent_compare.csv"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"
import json, numpy as np, pandas as pd
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
W = "work/satellite/D"
P = pd.read_csv("skydex_repo/findings/code/roman-1020-kbo-candidates/two_date_links.csv")
ROWS = [("SH-R1020-048 = SH-R1020-049", "real_048_049", None, None),
        ("SH-R1020-057 = SH-R1020-059", "real_057_059", None, None),
        ("SH-R1020-051", "real_S5_020_051", "parentpos_051", ("1020_1024_r141_S5_020", "SH-R1020-051")),
        ("SH-R1020-060", "real_S5_004_060", "parentpos_060", ("1020_1024_r141_S5_004", "SH-R1020-060"))]

def rng(tag, th):
    g = pd.read_csv("%s/ranges/%s_grid.csv" % (W, tag)); g = g[g.bound & (g.dchi2 <= th)]
    return g.r.min(), g.r.max(), g.inc.min(), g.inc.max()

def fit(tag):
    for d in ("fits", "ranges"):
        f = "%s/%s/%s.json" % (W, d, tag)
        if os.path.exists(f): return json.load(open(f))
    j = "%s/fits/sens_%s.json" % (W, tag)
    return json.load(open(j))

out, L = [], ["Parent entry (two_date_links.csv) against this project's fits. Parent ranges: as published (definition stated in the parent",
              "only for 057=059: zero line-of-sight velocity, chi-squared within 4 of the minimum). Ours: bound grid orbits of one N-body fit,",
              "line-of-sight velocity free, delta chi2 <= 1 / 4 / 9. 'parent pos' = the same fit with the parent's own 2026-10-24 positions.", ""]
for body, tag, ptag, trk in ROWS:
    p = P[P.body == body].iloc[0]
    for src, t in (("ours", tag), ("parent pos", ptag)):
        if t is None: continue
        j = fit(t); r = {th: rng(t, th) for th in (1, 4, 9)}
        out.append(dict(body=body, positions=src, tag=t, parent_rms_mas=p.joint_fit_rms_mas, parent_r_low=p.r_au_low, parent_r_high=p.r_au_high,
                        chi2_dof=round(j["chi2_dof"], 3), rms_mas=round(j["rms_mas"], 1), r1_low=r[1][0], r1_high=r[1][1], r4_low=r[4][0], r4_high=r[4][1],
                        r9_low=r[9][0], r9_high=r[9][1], inc9_low=r[9][2], inc9_high=r[9][3]))
        L.append("%-28s %-10s parent: rms %4.1f mas, %2d-%2d au | here: chi2/dof %.2f, rms %4.1f mas, r %.1f-%.1f (dchi2<=1), %.1f-%.1f (<=4), %.1f-%.1f au (<=9), i %.1f-%.1f deg"
                 % (body, src, p.joint_fit_rms_mas, p.r_au_low, p.r_au_high, j["chi2_dof"], j["rms_mas"], r[1][0], r[1][1], r[4][0], r[4][1], r[9][0], r[9][1], r[9][2], r[9][3]))
    if trk:
        a = pd.read_csv("%s/%s_obs.csv" % (W, trk[0])); b = pd.read_csv("%s/%s_1024p_obs.csv" % (W, trk[1]))
        d = np.hypot((a.ra - b.ra) * np.cos(np.radians(a.dec)), a.dec - b.dec) * 3.6e6
        L.append("%-28s first-date track %s = parent's added track: %d of %d detections in the same exposure and detector, position difference median %.1f mas, max %.1f mas"
                 % (body, trk[0].replace("1020_1024_r141_", "1024_"), len(b), len(a), np.median(d), d.max()))
pd.DataFrame(out).to_csv(W + "/D11_parent_compare.csv", index=False)
open(W + "/D11_parent_compare.txt", "w").write("\n".join(L) + "\n"); print("\n".join(L))
