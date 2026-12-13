"""D6: figure for the two-visit-links follow-up. Left: chi2 per degree of freedom of every joint fit (the 4 linked pairs, the other
52 cross-date pairs of the field, and the translated/mirrored controls of the linked pairs), log scale, with the LINK limit of 2.
Right: residuals of the one orbit through SH-R1020-048 (2026-10-24) and SH-R1020-049 (2026-11-01), east and north, against time
within each visit. Palette: reference categorical slots 1-3 (checked with the dataviz validator: all checks pass, contrast WARN,
so every series is also labelled and marked by shape).
-> work/satellite/D/two_visit_links.webp (1024 x 512) and two_visit_links_points.csv"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"
import numpy as np, pandas as pd, io
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image
INK, SUB, GRID = "#191919", "#666666", "#e6e6e6"; C1, C2, C3 = "#257de0", "#f47230", "#00b894"
L = pd.read_csv("work/satellite/D/D4_links.csv"); R = pd.read_csv("work/satellite/D/resid/real_048_049_residuals.csv")
fig, (a, b) = plt.subplots(1, 2, figsize=(10.24, 5.12), dpi=100, gridspec_kw=dict(width_ratios=[1.05, 1]))
groups = [("linked pairs", L[(L.kind == "real") & L.link], C1, "o"), ("other pairs of the field", L[(L.kind == "real") & ~L.link], C2, "s"), ("controls of the linked pairs\n(translated or mirrored)", L[L.kind == "ctl"], C3, "^")]
rng = np.random.default_rng(1); pts = []
for k, (lab, g, c, m) in enumerate(groups):
    y = k + rng.uniform(-0.18, 0.18, len(g)); a.plot(g.chi2_dof, y, m, ms=8 if k == 0 else 6, mfc=c, mec="white", mew=0.8, ls="none")
    a.text(1.4, k + 0.32, "%s: %d fits" % (lab.split("\n")[0], len(g)), color=INK, fontsize=9)
    for r, yy in zip(g.itertuples(), y): pts.append(dict(panel="chi2", group=lab.replace("\n", " "), pair="%s-%s" % (r.X, r.Y), realisation=r.realisation, chi2_dof=r.chi2_dof, y=yy))
a.axvline(2, color=SUB, lw=1, ls="--"); a.text(2.3, -0.5, "LINK limit, chi2/dof = 2", color=SUB, fontsize=8.5, va="bottom")
a.set_xscale("log"); a.set_xlim(0.5, 1e6); a.set_ylim(-0.6, 2.7); a.set_yticks([]); a.set_xlabel("chi-squared per degree of freedom of the best orbit", color=INK)
a.set_title("One N-body orbit through two tracks of field r141", fontsize=10.5, color=INK, loc="left")
t = R.mjd_tdb.values; v = R.trk.values; th = np.where(v == 0, (t - t[v == 0].min()) * 24, (t - t[v == 1].min()) * 24 + 3.2)
for comp, m, lab in (("res_E_mas", "o", "east"), ("res_N_mas", "^", "north")):
    for k, c, d in ((0, C1, "2026-10-24 (048)"), (1, C2, "2026-11-01 (049)")):
        s = v == k; b.plot(th[s], R[comp][s], m, ms=6.5, mfc=c if comp == "res_E_mas" else "white", mec=c, mew=1.4, ls="none", label="%s, %s" % (d, lab))
        for x_, y_ in zip(th[s], R[comp][s]): pts.append(dict(panel="residuals_048_049", group=d, pair=comp, realisation="", chi2_dof=np.nan, x_hours=x_, y=y_))
b.axhline(0, color=SUB, lw=1); b.set_xlabel("hours from the first detection of each visit (second visit offset by 3.2 h)", color=INK, fontsize=9)
b.set_ylabel("residual (mas)", color=INK); b.set_title("SH-R1020-048 + 049: residuals, rms 8.4 mas", fontsize=10.5, color=INK, loc="left")
b.legend(fontsize=8, frameon=False, loc="upper right", ncol=1); b.set_ylim(-45, 60)
for ax in (a, b):
    ax.tick_params(colors=SUB, labelsize=9); ax.grid(color=GRID, lw=0.8); ax.set_axisbelow(True)
    for s_ in ax.spines.values(): s_.set_color(GRID)
fig.tight_layout(); buf = io.BytesIO(); fig.savefig(buf, format="png", facecolor="white"); buf.seek(0)
Image.open(buf).convert("RGB").resize((1024, 512)).save("work/satellite/D/two_visit_links.webp", "WEBP", quality=88)
pd.DataFrame(pts).to_csv("work/satellite/D/two_visit_links_points.csv", index=False); print("figure %d bytes" % os.path.getsize("work/satellite/D/two_visit_links.webp"))
