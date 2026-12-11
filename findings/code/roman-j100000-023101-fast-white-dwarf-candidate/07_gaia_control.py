"""Positive control 6c: recovered against Gaia DR3 proper motions. usage: 07_gaia_control.py <field>"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmcore import *
field = sys.argv[1]; O = W + "/" + field
T = pd.read_parquet(O + "/pm_all.parquet")
g = T[np.isfinite(T.g_pmra) & (T.g_ruwe < 1.4) & T.used & ~T.notie & ~T.E & ~T.R1 & ~T.R2a & ~T.R3 & ~T.R4 & ~T.R6 & ~T.R7 & T.star & T.pointlike].copy()
out = ["Gaia control, clean star sample: %d stars, G %.1f-%.1f, first-epoch mag %.1f-%.1f" % (len(g), g.g_phot_g_mean_mag.min(), g.g_phot_g_mean_mag.max(), g.mag.min(), g.mag.max())]
for ax, a, b, e in [("RA", "pmx", "g_pmra", "g_pmra_error"), ("Dec", "pmy", "g_pmdec", "g_pmdec_error")]:
    x = g[b].values; y = g[a].values; w = 1 / (g[e].values ** 2 + g.pm_err.values ** 2 * 0 + 0.3 ** 2)
    A = np.c_[x, np.ones(len(x))]; sel = np.ones(len(x), bool)
    for _ in range(4):
        cov = np.linalg.inv((A[sel] * w[sel, None]).T @ A[sel]); p = cov @ (A[sel] * w[sel, None]).T @ y[sel]
        r = y - A @ p; s = mad_sigma(r[sel]); sel = np.abs(r) < 4 * s
    out.append("%s: slope %.4f +/- %.4f, offset %.3f +/- %.3f mas/yr, residual MAD %.2f mas/yr (median Gaia error %.2f), Gaia pm range %.1f to %.1f" % (
        ax, p[0], np.sqrt(cov[0, 0]) * max(1, np.sqrt(np.sum(w[sel] * r[sel] ** 2) / (sel.sum() - 2))), p[1], np.sqrt(cov[1, 1]) * max(1, np.sqrt(np.sum(w[sel] * r[sel] ** 2) / (sel.sum() - 2))), s, np.median(g[e]), x.min(), x.max()))
g["dpx"] = g.pmx - g.g_pmra; g["dpy"] = g.pmy - g.g_pmdec
# outliers: > 5 sigma of combined errors, using the point-source noise measured here (MAD of residuals in G bins) plus Gaia errors
g["gbin"] = np.floor(g.g_phot_g_mean_mag)
for gb, q in g.groupby("gbin"):
    out.append("  G %2.0f: n %4d  residual MAD (%.2f, %.2f) mas/yr  median Gaia error %.2f  implied Roman-ACS error %.2f" % (gb, len(q), mad_sigma(q.dpx), mad_sigma(q.dpy), np.median(np.r_[q.g_pmra_error, q.g_pmdec_error]),
               np.sqrt(max(0.5 * (mad_sigma(q.dpx) ** 2 + mad_sigma(q.dpy) ** 2) - np.median(np.r_[q.g_pmra_error, q.g_pmdec_error]) ** 2, 0))))
sx = np.sqrt(g.g_pmra_error ** 2 + 0.35 ** 2); sy = np.sqrt(g.g_pmdec_error ** 2 + 0.35 ** 2)
g["nsig"] = np.hypot(g.dpx / sx, g.dpy / sy)
o = g[g.nsig > 5]
out.append("outliers (> 5 sigma with a 0.35 mas/yr Roman-ACS term): %d of %d" % (len(o), len(g)))
for _, r in o.sort_values("nsig", ascending=False).iterrows():
    out.append("   Gaia %d G %.2f RUWE %.2f params %d: Gaia (%.2f, %.2f) +/- (%.2f, %.2f); here (%.2f, %.2f); nsig %.1f" % (r.g_source_id, r.g_phot_g_mean_mag, r.g_ruwe, r.g_astrometric_params_solved, r.g_pmra, r.g_pmdec, r.g_pmra_error, r.g_pmdec_error, r.pmx, r.pmy, r.nsig))
open(O + "/gaia_control.txt", "w").write("\n".join(out) + "\n"); print("\n".join(out))
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 3, figsize=(15, 4.6))
for k, (a, b, lab) in enumerate([("pmx", "g_pmra", "RA"), ("pmy", "g_pmdec", "Dec")]):
    ax[k].plot(g[b], g[a], ".", ms=3, color="#1f77b4"); lim = [-60, 40]; ax[k].plot(lim, lim, "-", color="0.5", lw=0.8)
    ax[k].set_xlim(lim); ax[k].set_ylim(lim); ax[k].set_xlabel("Gaia DR3 proper motion in %s (mas/yr)" % lab); ax[k].set_ylabel("Roman - earlier epoch, tied to galaxies (mas/yr)")
ax[2].plot(g.g_phot_g_mean_mag, g.dpx, ".", ms=3, color="#1f77b4", label="RA"); ax[2].plot(g.g_phot_g_mean_mag, g.dpy, ".", ms=3, color="#d95f02", label="Dec")
ax[2].set_ylim(-6, 6); ax[2].set_xlabel("Gaia G"); ax[2].set_ylabel("recovered - Gaia (mas/yr)"); ax[2].legend()
fig.suptitle("%s: Gaia stars as positive control (%d stars)" % (field, len(g))); fig.tight_layout(); fig.savefig(O + "/gaia_control.png", dpi=110)
