import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

W = "work/muse_bulgenonlin"
S = "skydex/muse_bulgenonlin/roman-bulge-1054-nonlinearity-residual-curvature-measurement"
os.makedirs(S, exist_ok=True)

def save(fig, name):
    path = f"{S}/{name}"
    for dpi in (150, 120, 100, 85):
        fig.savefig(path, dpi=dpi)
        if os.path.getsize(path) <= 145000:
            break
    print(name, os.path.getsize(path), "bytes")
    plt.close(fig)

bins_p = pd.read_csv(f"{W}/bins_pooled.csv")
bins_f = pd.read_csv(f"{W}/bins_filter.csv")
g_filt = pd.read_csv(f"{W}/gamma_filter.csv")
g_det = pd.read_csv(f"{W}/gamma_detector.csv")
g_sub = pd.read_csv(f"{W}/gamma_subfield.csv")
g_quad = pd.read_csv(f"{W}/gamma_quadrant.csv")
ctrl = pd.read_csv(f"{W}/controls.csv")

# fig_residual: binned medians pooled (top) and per filter (bottom), quadratic overlays from tables via bins+fit params
fig, axes = plt.subplots(2, 1, figsize=(8, 6.5), sharex=True)
ax = axes[0]
cen = 0.5 * (bins_p.bin_lo + bins_p.bin_hi)
ax.errorbar(cen, bins_p.median_delta, yerr=bins_p.mad_delta / np.sqrt(np.maximum(bins_p.n, 1)), fmt="o-", ms=3, lw=1)
ax.axhline(0, color="k", lw=0.8)
ax.set_ylabel("median Delta (mag)")
ax.set_title("Bulge 1054 unsaturated residual vs Gaia prediction (faint-end fit), pooled")
for i, lab in enumerate(bins_p.n):
    ax.annotate(str(int(lab)), (cen.iloc[i], bins_p.median_delta.iloc[i]), fontsize=6, ha="center", va="bottom")
ax = axes[1]
for f, g in bins_f.groupby("filt"):
    ax.errorbar(0.5 * (g.bin_lo + g.bin_hi), g.median_delta, fmt="o-", ms=3, lw=1, label=f)
ax.axhline(0, color="k", lw=0.8)
ax.set_xlabel("predicted AB magnitude (faint-end Gaia prediction)")
ax.set_ylabel("median Delta (mag)")
ax.legend(fontsize=7, ncol=3, frameon=False)
fig.tight_layout(); save(fig, "fig_residual.png")

# fig_detector: gamma forest per detector with bootstrap SE (amended stacked model if available)
try:
    g_det = pd.read_csv(f"{W}/amended_gamma_detector.csv").rename(columns={})
    _amended_det = True
except Exception:
    _amended_det = False
fig, ax = plt.subplots(figsize=(8, 5.2))
d = g_det.sort_values("det")
y = np.arange(len(d))
se = d.gamma_boot_se.values
ax.errorbar(d.gamma.values, y, xerr=se, fmt="o", ms=4)
ax.axvline(0, color="k", lw=0.8)
ax.set_yticks(y); ax.set_yticklabels([f"wfi{int(v):02d} n={int(n)}" for v, n in zip(d.det, d.n)], fontsize=7)
ax.set_xlabel("gamma (mag per mag^2), quadratic curvature in predicted AB")
ax.set_title("Per-detector residual curvature (" + ("AMENDED A1 stacked model" if _amended_det else "pooled filters") + ", bootstrap SE)")
fig.tight_layout(); save(fig, "fig_detector.png")

# fig_subfield: pointing subfield gammas + quadrant gamma ranges
fig, axes = plt.subplots(1, 2, figsize=(8.5, 4.8))
ax = axes[0]
try:
    g_sub = pd.read_csv(f"{W}/amended_gamma_subfield.csv")
except Exception:
    pass
s = g_sub.sort_values("subfield")
ax.errorbar(s.gamma.values, np.arange(len(s)), xerr=s.se_gamma.values, fmt="o", ms=4)
ax.axvline(0, color="k", lw=0.8)
ax.set_yticks(np.arange(len(s))); ax.set_yticklabels([f"sub{int(v)} n={int(n)}" for v, n in zip(s.subfield, s.n)], fontsize=7)
ax.set_xlabel("gamma (mag/mag^2)"); ax.set_title("Per pointing subfield (0-5)")
ax = axes[1]
try:
    g_quad = pd.read_csv(f"{W}/amended_gamma_quadrant.csv")
except Exception:
    pass
q = g_quad[~g_quad.small.astype(str).str.lower().isin(["true", "1"])].copy()
if len(q):
    v = q.gamma.values
    ax.hist(v, bins=max(8, min(24, len(v) // 3)))
    ax.axvline(0, color="k", lw=0.8)
    ax.set_xlabel("gamma (mag/mag^2)"); ax.set_ylabel("detector-quadrants")
    ax.set_title(f"Quadrant gammas (n_ok={len(q)} of {len(g_quad)})")
else:
    ax.text(0.5, 0.5, "no quadrant meets n>=100 rule", ha="center")
fig.tight_layout(); save(fig, "fig_subfield.png")

# fig_controls: gamma comparisons pooled/TierB/kron/split/shuffle
fig, axes = plt.subplots(1, 2, figsize=(8.5, 4.8))
def pick(name, group):
    r = ctrl[(ctrl.control == name) & (ctrl.group.astype(str) == str(group))]
    return float(r.gamma.iloc[0]) if len(r) else np.nan
labels = ["real pooled", "C1 shuffle", "C3 TierB", "C6 kron", "C4 parity0", "C4 parity1"]
vals = [np.nan, pick("C1_gaia_shuffle", "pooled"), pick("C3_tierB", "pooled"), pick("C6_kron", "pooled"),
        pick("C4_split_half_exposures", "parity0"), pick("C4_split_half_exposures", "parity1")]
try:
    gp = pd.read_csv(f"{W}/gamma_pooled.csv")
    vals[0] = float(gp.gamma.iloc[0])
except Exception:
    pass
ax = axes[0]
ax.barh(np.arange(len(labels)), vals)
ax.axvline(0, color="k", lw=0.8)
ax.set_yticks(np.arange(len(labels))); ax.set_yticklabels(labels, fontsize=7)
ax.set_xlabel("pooled gamma (mag/mag^2)"); ax.set_title("Controls: pooled curvature")
ax = axes[1]
rows = ctrl[ctrl.control == "C7_colour_tercile"]
if len(rows):
    ax.barh(np.arange(len(rows)), rows.gamma.values)
    ax.set_yticks(np.arange(len(rows))); ax.set_yticklabels([f"tercile{i+1}" for i in range(len(rows))], fontsize=7)
ax.axvline(0, color="k", lw=0.8)
ax.set_xlabel("gamma (mag/mag^2)"); ax.set_title("C7 colour-tercile gammas")
fig.tight_layout(); save(fig, "fig_controls.png")
print("DONE 03_figs")
