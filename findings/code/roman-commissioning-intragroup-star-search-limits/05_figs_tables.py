import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = pd.read_csv("work/muse_intragroupstars/results/summary_tiers.csv")
B = pd.read_csv("work/muse_intragroupstars/results/profiles_tiers.csv")
try:
    I = pd.read_csv("work/muse_intragroupstars/results/injections.csv")
except Exception:
    I = pd.DataFrame()
os.makedirs("work/muse_intragroupstars/figs", exist_ok=True)

# Figure 1: aperture excess significance (all tier) per cluster
fig, ax = plt.subplots(figsize=(10, 4.2))
r = R[R.tier == "all"].reset_index(drop=True)
x = np.arange(len(r))
ax.errorbar(x, r.E_real, yerr=r.off_sd, fmt="o", ms=4, capsize=2)
ax.axhline(0, color="k", lw=0.8)
for i, row in r.iterrows():
    if row.PASS:
        ax.plot(i, row.E_real, "o", ms=11, mfc="none", mec="r", mew=1.5)
ax.set_xticks(x); ax.set_xticklabels([f"{n[:18]}" for n in r.name], rotation=45, ha="right", fontsize=7)
ax.set_ylabel("Aperture excess counts (all tier)")
ax.set_title("Resolved point-source excess: real vs offset-scatter error (red ring = PASS)")
fig.tight_layout(); fig.savefig("work/muse_intragroupstars/figs/aperture_excess.png", dpi=110)
plt.close(fig)

# Figure 2: radial excess density profiles (all tier), small multiples by program rows
fig, axes = plt.subplots(4, 5, figsize=(13, 9), squeeze=False)
axes = axes.ravel()
for ax, (name, g) in zip(axes, B[B.tier == "all"].groupby("name", sort=False)):
    gg = g.sort_values("bin_lo")
    dens = gg.excess / gg.area.replace(0, np.nan)
    err = gg.off_sd / gg.area.replace(0, np.nan)
    ax.errorbar((gg.bin_lo + gg.bin_hi) / 2, dens, yerr=err, fmt="o-", ms=3, lw=1)
    ax.axhline(0, color="k", lw=0.7)
    ax.set_title(str(name)[:26], fontsize=8)
    ax.ticklabel_format(style="sci", axis="y")
    for lab in ax.get_xticklabels() + ax.get_yticklabels():
        lab.set_fontsize(7)
for ax in axes[len(r):]:
    ax.axis("off")
fig.suptitle("Radial excess point-source density vs radius (all tier; annulus-subtracted)")
fig.tight_layout(rect=[0, 0, 1, 0.97]); fig.savefig("work/muse_intragroupstars/figs/radial_profiles.png", dpi=110)
plt.close(fig)

# Figure 3: injection recovery
if len(I):
    fig, ax = plt.subplots(figsize=(7, 4))
    for tier, g in I.groupby("tier"):
        gg = g.groupby("n_inj").recovery.median()
        ax.plot(gg.index, gg.values, "o-", label=tier)
    ax.axhline(1.0, color="k", ls=":", lw=0.8)
    ax.set_xlabel("Injected sources per clump"); ax.set_ylabel("Median recovered fraction (effective/total)")
    ax.set_title("Catalogue-clump injection recovery at offset centres"); ax.legend()
    fig.tight_layout(); fig.savefig("work/muse_intragroupstars/figs/injection_recovery.png", dpi=110)
    plt.close(fig)

# Tables bundle
L = []
L.append("# muse_intragroupstars tables\n")
L.append(f"Clusters x tiers summarised: {len(R)} rows (19 clusters x 4 tiers in RULES).\n")
for tier in ["all", "blue", "mid", "red"]:
    L.append(f"\n### summary_tiers tier={tier}\n")
    cols = ["prog", "name", "n_ap", "cov_ap", "n_ann", "cov_ann", "E_real", "off_mean", "off_sd",
            "off_max", "z_scatter", "z_pois", "n_valid_off", "n_inner_2s", "n_quad_pos", "n_quad_valid",
            "c1", "c2", "c3", "c4", "PASS", "frac_exc", "f95", "real_valid", "d_ext_nearest"]
    L.append(R[R.tier == tier][cols].to_string(index=False))
L.append("\n### profiles_tiers (all rows)\n")
L.append(B.to_string(index=False))
if len(I):
    L.append("\n### injections summary\n")
    L.append(I.groupby(["tier", "n_inj"]).recovery.agg(["count", "median", "mean", "std"]).to_string())
    L.append("\n### injections_all\n")
    L.append(I.to_string(index=False))
L.append("\n### calibration\n")
try:
    L.append(open("work/muse_intragroupstars/results/calibration.txt").read())
except Exception as e:
    L.append(str(e))
open("work/muse_intragroupstars/results/tables.txt", "w").write("\n".join(L))
print("figs+tables done; PASS by tier:", R.groupby("tier").PASS.sum().to_dict())
