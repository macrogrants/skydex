"""D8: tables of the two-visit-links follow-up, copied or bundled from work/satellite/D into skydex/satellite/r141-two-visit-links/.
Computed here: only the range summary (bound grid nodes of D7 within delta chi2 1 and 9 of the best). Nothing else is recomputed.
usage: D8_link_products.py"""
import os, shutil, glob, pandas as pd
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
W = "work/satellite/D"; O = "skydex/satellite/r141-two-visit-links"; os.makedirs(O + "/code", exist_ok=True)
PAIRS = [("048_049", "SH-R1020-048", "SH-R1020-049"), ("057_059", "SH-R1020-057", "SH-R1020-059"), ("S5_004_060", "1024_S5_004 (unpublished)", "SH-R1020-060"), ("S5_020_051", "1024_S5_020 (unpublished)", "SH-R1020-051")]
L = ["Ranges over BOUND grid orbits of one joint N-body fit (D7_link_ranges.py: 2.5% steps in distance x 31 radial velocities, one 3x3 refinement).",
     "The grid is coarse, so the limits are approximate to about one grid step (0.8% in distance). Eccentricity and semi-major axis are not",
     "constrained by an 8-day arc; distance from the Sun and inclination are.", ""]
for t, a, b in PAIRS:
    g = pd.read_csv("%s/ranges/real_%s_grid.csv" % (W, t)); g = g[g.bound]; L.append("%s + %s (%d bound nodes):" % (a, b, len(g)))
    for th in (1, 9):
        s = g[g.dchi2 <= th]
        L.append("  delta chi2 <= %d (%4d nodes): distance from Roman %.1f-%.1f au, from the Sun %.1f-%.1f au, inclination %.1f-%.1f deg, a %.0f-%.0f au, e %.2f-%.2f, perihelion %.1f-%.1f au"
                 % (th, len(s), s.rho.min(), s.rho.max(), s.r.min(), s.r.max(), s.inc.min(), s.inc.max(), s.a.min(), s.a.max(), s.e.min(), s.e.max(), s.q.min(), s.q.max()))
    L.append("")
open(O + "/orbit_ranges.txt", "w").write("\n".join(L))
shutil.copy("work/satellite/RULES_D_2026-12-12.txt", O + "/rules_links.txt")
for f in ("D1_map.txt", "D2_gate.csv", "D2_gate.txt", "D4_links.csv", "D4_links.txt", "two_visit_links.webp", "two_visit_links_points.csv"): shutil.copy("%s/%s" % (W, f), "%s/%s" % (O, f.replace("D1_", "").replace("D2_", "cloud_").replace("D4_", "joint_fits_")))
R = []
for t, a, b in PAIRS:
    r = pd.read_csv("%s/resid/real_%s_residuals.csv" % (W, t)); r.insert(0, "pair", t); r.insert(1, "track", [a if k == 0 else b for k in r.trk]); R.append(r)
pd.concat(R).drop(columns=["trk"]).to_csv(O + "/positions_and_residuals.csv", index=False)
# added 2026-12-13: latent-image test (D9) and the comparison with the parent's own two-date links (D10, D11)
for f, g in (("D9_latent.txt", "latent_check.txt"), ("D9_latent.csv", "latent_check.csv"), ("D11_parent_compare.txt", "parent_comparison.txt"), ("D11_parent_compare.csv", "parent_comparison.csv")):
    shutil.copy("%s/%s" % (W, f), "%s/%s" % (O, g))
for f in ("D0_extra_obs.py", "D0b_sh_obs.py", "D1_map_tracks.py", "D2_cloud_gate.py", "D3_jointfit.py", "D3_jobs.py", "D3_run_gated.sh", "D4_summary.py", "D5_link_residuals.py", "D6_link_figure.py", "D7_link_ranges.py", "D8_link_products.py", "D9_latent_r141.py", "D10_parent_positions.py", "D11_parent_compare.py", "clib.py"):
    shutil.copy("code/satellite/" + f, O + "/code/" + f)
print("\n".join(L)); print(sorted(os.listdir(O)))
