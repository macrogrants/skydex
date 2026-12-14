import os
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1"); os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

W = "work/muse_1026nonlin"
S = "skydex/muse_1026nonlin/roman-1026-unsaturated-nonlinearity-curvature-measurement"
os.makedirs(S, exist_ok=True)
bp = pd.read_csv(f"{W}/bins_pooled.csv")
cells = pd.read_csv(f"{W}/curvature_perdet.csv")
pooled = pd.read_csv(f"{W}/curvature_pooled.csv").iloc[0]
ctrl = pd.read_csv(f"{W}/controls.csv")
planted = pd.read_csv(f"{W}/planted.csv")
diag = pd.read_csv(f"{W}/bright_excess_diag.csv")

# fig1 pooled differential logR (viewer)
fig, ax = plt.subplots(figsize=(7.5, 4.2))
b = bp[(bp.bin_lo >= 17) & (bp.bin_hi <= 21)].copy()
x = (b.bin_lo.values + b.bin_hi.values) / 2
ax.errorbar(x, b.med_logR.values, yerr=np.abs(b.se_r.values) * 0.4, fmt="o-", ms=4, capsize=3, label="pooled median logR")
ax.axhline(0, color="k", lw=0.8)
ax.axvspan(19, 20, color="grey", alpha=0.15, label="reference bin [19,20)")
for xi, yi, ni in zip(x, b.med_logR.values, b.n.values):
    ax.annotate(f"n={int(ni)}", (xi, yi), textcoords="offset points", xytext=(0, 7), ha="center", fontsize=7)
ax.set_xlabel("predicted F146 magnitude"); ax.set_ylabel("median logR = log10(F_obs/F_pred) (dex)")
ax.set_title("Program 1026 single F146 exposure: pooled logR vs predicted mag\n(grey band = [19,20) reference bin)")
ax.legend(fontsize=8); fig.tight_layout(); fig.savefig(f"{S}/fig1_pooled_bins.png", dpi=130); plt.close(fig)

# fig2 per-detector q forest (viewer figure in entry images.figure will point here)
fig, ax = plt.subplots(figsize=(7.5, 4.6))
c = cells.copy()
y = np.arange(len(c))
meas = c.measurable.values.astype(bool) if "measurable" in c else np.zeros(len(c), bool)
err = np.where(np.isfinite(c.q_scramble_sd.values), c.q_scramble_sd.values, np.nan)
ax.errorbar(c.q.values, y, xerr=err, fmt="none", ecolor="grey", capsize=3)
ax.plot(c.q.values[meas], y[meas], "o", ms=5, label="measurable")
ax.plot(c.q.values[~meas], y[~meas], "s", ms=5, mfc="none", label="not measurable")
ax.axvline(0, color="k", lw=0.8)
ax.axvline(pooled.q, color="tab:red", ls="--", lw=1.2, label=f"pooled q={pooled.q:+.4f}")
sd = pooled.q_scramble_sd
ax.axvspan(pooled.q - 3 * sd, pooled.q + 3 * sd, color="tab:red", alpha=0.08)
ax.set_yticks(y); ax.set_yticklabels([f"wfi{int(d):02d}" for d in c.det.values])
ax.invert_yaxis()
ax.set_xlabel("quadratic curvature q (mag/mag^2); bars = permutation SD (measurable only)")
ax.set_title("Per-detector q, program 1026 F146, mag_pred [18,21)")
ax.legend(fontsize=8); fig.tight_layout(); fig.savefig(f"{S}/fig2_q_perdet.png", dpi=130); plt.close(fig)

# fig3 controls
names = ["C1_perm_pooled", "C2_split_h0", "C2_split_h1", "C3a_cubic", "C3b_blue", "C3b_mid", "C3b_red",
         "C4_anchor18", "C5_sep005", "C5_loose", "C6_noiso", "C8_anchor_only", "C9b_detparity_even", "C9b_detparity_odd", "C10_aper08"]
vals = []
for nm in names:
    s = ctrl[ctrl.ctrl == nm]
    vals.append(float(s.q.values[0]) if len(s) else np.nan)
fig, axes = plt.subplots(1, 2, figsize=(9, 3.8), gridspec_kw={"width_ratios": [1.6, 1]})
ax = axes[0]
yy = np.arange(len(names))
ax.plot(vals, yy, "o-", ms=4)
ax.axvline(0, color="k", lw=0.8); ax.axvline(pooled.q, color="tab:red", ls="--", label=f"primary q={pooled.q:+.4f}")
ax.axvspan(-3 * pooled.q_scramble_sd, 3 * pooled.q_scramble_sd, color="grey", alpha=0.15, label="3x scramble SD (pooled)")
ax.set_yticks(yy); ax.set_yticklabels(names, fontsize=7); ax.invert_yaxis()
ax.set_xlabel("q (mag/mag^2)"); ax.set_title("Control q values vs primary (red dashed)"); ax.legend(fontsize=7)
ax = axes[1]
terc = [vals[names.index(n)] for n in ["C3b_blue", "C3b_mid", "C3b_red"]]
ax.bar(["blue", "mid", "red"], terc, color=["tab:blue", "tab:orange", "tab:red"])
ax.axhline(0, color="k", lw=0.8); ax.axvline(-0.5, color="none")
ax.set_ylabel("q"); ax.set_title("Colour terciles")
fig.tight_layout(); fig.savefig(f"{S}/fig3_controls.png", dpi=130); plt.close(fig)

# fig4 planted + diagnostic
fig, axes = plt.subplots(1, 2, figsize=(8.5, 3.8))
ax = axes[0]
pl = planted[planted.sign != "zero"]
ax.errorbar(pl.q_plant_fit.values, pl.increment.values, fmt="o", ms=6, capsize=3)
lim = max(np.nanmax(np.abs(pl.q_plant_fit.values)) * 1.3, 0.01)
ax.plot([-lim, lim], [-lim, lim], "k--", lw=1, label="perfect recovery y=x")
ax.set_xlabel("q fitted to Delta alone"); ax.set_ylabel("q_planted - q_real")
ax.set_title("Planted curvature recovery (C7)"); ax.legend(fontsize=8)
ax = axes[1]
d0 = diag.iloc[0]
if np.isfinite(d0.excess_18_19):
    ax.errorbar([18.5], [d0.excess_18_19], yerr=[d0.se], fmt="o", capsize=4)
ax.axhline(0, color="k", lw=0.8)
ax.set_xticks([18.5]); ax.set_xticklabels(["[18,19)"])
ax.set_ylabel("excess r (mag)"); ax.set_title("A4 faint-linear diagnostic\n(positive = bright-end suppression)")
fig.tight_layout(); fig.savefig(f"{S}/fig4_planted_diag.png", dpi=130); plt.close(fig)
print("figs done")
for f in sorted(os.listdir(S)):
    print(f, os.path.getsize(os.path.join(S, f)))
