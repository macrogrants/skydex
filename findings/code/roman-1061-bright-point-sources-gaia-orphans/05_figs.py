import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import json, glob, numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
OUT = "work/muse_1061orphan"; os.makedirs(f"{OUT}/figs", exist_ok=True)
real = pd.read_csv(f"{OUT}/rates_real.csv"); sh = pd.read_csv(f"{OUT}/rates_shifts.csv")
shg = sh.groupby("stratum").orphan_rate1.mean().rename("shift_mean")
real = real.merge(shg, on="stratum")
fig, ax = plt.subplots(figsize=(7, 4))
x = np.arange(len(real)); w = 0.38
ax.bar(x - w / 2, real.orphan_rate1, w, label="real")
ax.bar(x + w / 2, real.shift_mean, w, label="shifted mean (4x +-30as)")
ax.set_xticks(x); ax.set_xticklabels(real.stratum, rotation=20, ha="right")
ax.set_ylabel("orphan fraction (no Gaia DR3/DR4 <=1as propagated)")
ax.set_title("1061 (Abell 3128) bright Roman sources: Gaia orphan rate per F158 stratum")
for xi, r in zip(x, real.itertuples()):
    ax.text(xi - w / 2, r.orphan_rate1 + 0.01, f"{int(r.orphan1)}/{int(r.n)}", ha="center", fontsize=7)
ax.legend(); ax.set_ylim(0, max(1.05, float(real.orphan_rate1.max()) * 1.15))
fig.tight_layout(); fig.savefig(f"{OUT}/figs/fig_rates.png", dpi=110); plt.close(fig)
S = json.load(open(f"{OUT}/select_summary.json"))
steps = [("bright parents", S["bright_parents"]), ("orphan <=1as", S["bright_orphan1"]),
         ("pass G2 far>2as", S["gate_counts"]["G2_far"]), ("pass G3 noPMsuspect", S["gate_counts"]["G3_nopm"]),
         ("pass G4 nn>=2as", S["gate_counts"]["G4_nn"]), ("pass G5 edge interior", S["gate_counts"]["G5_edge"]),
         ("pass G6 coverage", S["gate_counts"]["G6_cov"]),
         ("eligible (+extra cols)", S["eligible"]), ("pixel cap 40", S["cap_n"])]
fig, ax = plt.subplots(figsize=(7, 4))
ax.barh([s[0] for s in steps][::-1], [s[1] for s in steps][::-1])
ax.set_xlabel("sources"); ax.set_title("Frozen gate funnel (bright parent, 1061)")
for i, v in enumerate([s[1] for s in steps][::-1]): ax.text(v + max(S["bright_parents"] * 0.01, 1), i, str(v), va="center", fontsize=8)
fig.tight_layout(); fig.savefig(f"{OUT}/figs/fig_funnel.png", dpi=110); plt.close(fig)
for f in sorted(glob.glob(f"{OUT}/figs/*.png")):
    print(f, os.path.getsize(f))
