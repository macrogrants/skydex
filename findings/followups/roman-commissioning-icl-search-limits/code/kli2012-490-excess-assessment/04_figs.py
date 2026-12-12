import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import warnings, json
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

prof = pd.read_csv("work/muse_490/results/profiles.csv")
quad = pd.read_csv("work/muse_490/results/quadrants.csv")
det = pd.read_csv("work/muse_490/results/detector.csv")
with open("work/muse_490/results/summary.json") as f:
    S = json.load(f)
os.makedirs("skydex/muse_490/kli2012-490-excess-assessment/assets", exist_ok=True)

fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.2), gridspec_kw=dict(width_ratios=[1.5, 1, 1]))
ax = axes[0]
base = prof[prof.variant == "f158_primary_base"]
x = 0.5 * (base.r_in + base.r_out)
ax.errorbar(x, base.excess, yerr=base.sigma_bin, fmt="o-", color="#257de0", ms=3, lw=1, label="F158 base excess")
f62 = prof[prof.variant == "f062_primary_base"]
ax.errorbar(0.5 * (f62.r_in + f62.r_out), f62.excess, yerr=f62.sigma_bin, fmt="s--", color="#d2691e", ms=3, lw=1, label="F062 base excess")
pr = S["profile"]
xx = np.linspace(0, 290, 100)
ax.plot(xx, pr["A_exp"] * np.exp(-xx / pr["h_best"]), color="gray", lw=1, ls=":", label="best exp (h=%.0f\")" % pr["h_best"])
ax.axhline(0, color="k", lw=0.7)
ax.axhline(pr["chi_flat"] * 0 + np.average(base.excess), color="gray", lw=0.8, ls="-.", label="flat mean")
ax.set_xlabel("radius (arcsec)"); ax.set_ylabel("excess SB (nJy/arcsec$^2$)")
ax.set_title("(a) Excess profiles"); ax.legend(fontsize=7)

ax = axes[1]
q4 = quad[quad.which == "q4"].flux.values / 1e7
labs = ["NE", "SE", "SW", "NW"]
ax.bar(labs, q4, color=["#c0392b" if v > 0 else "#7f8c8d" for v in q4])
ax.axhline(0, color="k", lw=0.7)
ax.set_ylabel("quadrant flux (1e7 nJy)"); ax.set_title("(b) Quadrant fluxes (F158, <290\")")

ax = axes[2]
stack = np.array([[float(v) for v in r.split(";")] for r in det.stack_row.values])
im = ax.imshow(stack, origin="upper", cmap="RdBu_r")
ax.set_xlabel("tile pixel Y bin"); ax.set_ylabel("tile pixel X bin")
ax.set_title("(c) Detector stack (SB-med)")
cb = fig.colorbar(im, ax=ax, shrink=0.8)
cb.ax.tick_params(labelsize=7)
fig.tight_layout()
out_png = "skydex/muse_490/kli2012-490-excess-assessment/assets/kli2012-490-tests.png"
fig.savefig(out_png, dpi=140)
print("saved", out_png, os.path.getsize(out_png))
# also a sky cutout-style smoothed map is not committed (see tables); figure above suffices
