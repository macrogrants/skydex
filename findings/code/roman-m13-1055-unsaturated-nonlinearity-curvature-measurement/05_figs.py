import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd, json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
W = os.path.join(ROOT, "work/muse_m13nonlin")
OUT = os.path.join(ROOT, "skydex/muse_m13nonlin/roman-m13-1055-unsaturated-nonlinearity-curvature-measurement")
os.makedirs(OUT, exist_ok=True)
S = json.load(open(os.path.join(W, "summary.json")))
bins = pd.read_csv(os.path.join(W, "bins.csv"))
G = pd.read_csv(os.path.join(W, "k_per_group.csv"))
cent = lambda lo,hi: 0.5*(lo+hi)

# fig1 pooled bins per date
fig, ax = plt.subplots(figsize=(7,4.2))
for lab, col, mk in [("0","date0 (2026-10-02)","o"), ("1","date1 (2026-11-04/05)","s")]:
    b = bins[(bins.label=="per_date")&(bins.group.astype(str)==lab)&(bins.bin_lo<21)]
    ax.errorbar([cent(r.bin_lo,r.bin_hi) for r in b.itertuples()], b.dlogR, yerr=b.sig_med, marker=mk, capsize=3, label=col)
b = bins[(bins.label=="pooled_all_dates")&(bins.bin_lo<21)]
ax.errorbar([cent(r.bin_lo,r.bin_hi) for r in b.itertuples()], b.dlogR, yerr=b.sig_med, marker="D", color="black", capsize=3, label="pooled")
ax.axhline(0, color="grey", lw=0.8)
ax.set_xlabel("Gaia-predicted F146 mag (bin centre)"); ax.set_ylabel("dlogR vs [20,21) reference bin (dex)")
ax.set_title("M13 1055 unsaturated differential logR (faint-anchor transform)")
for r in b.itertuples():
    ax.annotate(f"n={int(r.n)}", (cent(r.bin_lo,r.bin_hi), r.dlogR), textcoords="offset points", xytext=(0,8), ha="center", fontsize=7)
ax.legend(fontsize=8); fig.tight_layout(); fig.savefig(os.path.join(OUT,"fig_pooled_bins.png"), dpi=130); plt.close(fig)

# fig2 per-group k forest
fig, ax = plt.subplots(figsize=(7,5.2))
Gm = G.sort_values(["date","det"]).reset_index(drop=True)
y = np.arange(len(Gm))
cols = np.where(Gm.measurable.values, "tab:blue", "0.7")
ax.errorbar(Gm.k, y, xerr=Gm.k_se, fmt="none", ecolor="0.6", capsize=2)
ax.scatter(Gm.k, y, c=cols, s=28)
for i, r in Gm.iterrows():
    ax.annotate(f"{r.grp} n={int(r.n)}", (r.k, i), textcoords="offset points", xytext=(4,0), fontsize=6.5, va="center")
perm_sd = S["perm"]["sd_all"]; p99 = S["perm"]["p99_all"]
ax.axvline(0, color="grey", lw=0.8)
ax.axvspan(-p99, p99, color="grey", alpha=0.15, label=f"permutation p99 |k| = {p99:.4f}")
ax.axvline(S["pool"]["all"]["k"], color="red", lw=1.2, label=f"pooled k = {S['pool']['all']['k']:+.4f}")
ax.set_yticks([]); ax.set_xlabel("k (dex per unit x=Fpred/Fref; k>0 = bright-end suppression)")
ax.set_title("Per-(detector,date) k (blue = frozen measurable rule)")
ax.legend(fontsize=8, loc="lower left"); fig.tight_layout(); fig.savefig(os.path.join(OUT,"fig_perdet.png"), dpi=130); plt.close(fig)

# fig3 colour split + sensitivities
fig, axes = plt.subplots(1,2, figsize=(8.5,3.8))
labs = ["blue", "red"]; ks = [S["colour"]["blue"]["k"], S["colour"]["red"]["k"]]; es = [S["colour"]["blue"]["k_se"], S["colour"]["red"]["k_se"]]
axes[0].errorbar(ks, [0,1], xerr=es, fmt="o", capsize=4)
axes[0].set_yticks([0,1]); axes[0].set_yticklabels(["bp_rp below median", "bp_rp above median"])
axes[0].axvline(0, color="grey", lw=0.8); axes[0].set_xlabel("k")
axes[0].set_title(f"colour split (diff {S['colour']['diff']:+.4f} +- {S['colour']['diff_se']:.4f})")
sens = [("primary anchor", S["pool"]["all"]["k"], S["pool"]["all"]["k_se"]),
        ("S-A brightflux", S["sens"]["k_A"], S["sens"]["k_A_se"]),
        ("S-B wide", S["sens"]["k_B"], S["sens"]["k_B_se"]),
        ("S-C cubic", S["sens"]["k_C"], S["sens"]["k_C_se"]),
        ("anchor self-null", S["sens"]["anchor_k"], S["sens"]["anchor_k_se"])]
axes[1].errorbar([s[1] for s in sens], range(len(sens)), xerr=[s[2] for s in sens], fmt="o", capsize=4)
axes[1].set_yticks(range(len(sens))); axes[1].set_yticklabels([s[0] for s in sens])
from matplotlib.ticker import MaxNLocator
axes[1].xaxis.set_major_locator(MaxNLocator(4))
axes[1].axvline(0, color="grey", lw=0.8); axes[1].set_xlabel("k")
axes[1].set_title("transform sensitivity")
fig.tight_layout(); fig.savefig(os.path.join(OUT,"fig_colour.png"), dpi=130); plt.close(fig)

# fig4 controls (tiers + permutation stats text-bars)
fig, axes = plt.subplots(1,2, figsize=(8.5,3.8))
tl = ["headline","T2_nn15","T3_sep05","T5_nogiso","T4_loose"]
tk = [S["tiers"][t]["k"] for t in tl]; te = [S["tiers"][t]["k_se"] for t in tl]; tn = [S["tiers"][t]["n"] for t in tl]
axes[0].errorbar(tk, range(len(tl)), xerr=te, fmt="o", capsize=4)
axes[0].set_yticks(range(len(tl))); axes[0].set_yticklabels([f"{t} (n={n})" for t,n in zip(tl,tn)], fontsize=8)
axes[0].axvline(0, color="grey", lw=0.8); axes[0].set_xlabel("pooled k"); axes[0].set_title("isolation/separation tiers")
axes[0].set_xlim(-0.25, 0.25)
txt = (f"planted incr {S['planted']['incr']:+.5f} (inj 0.005) PASS={S['planted']['pass_incr']}\n"
       f"perm SD {S['perm']['sd_all']:.5f}, p99|k| {S['perm']['p99_all']:.5f}, exceed {S['perm']['exceed_all']:.3f}\n"
       f"detector disp real {S['c4']['real_disp']:.5f} vs perm median {S['c4']['perm_median']:.5f}\n"
       f"split halves even {S['halves']['even']['k']:+.5f} odd {S['halves']['odd']['k']:+.5f}\n"
       f"date0 k {S['pool']['date0']['k']:+.5f} date1 k {S['pool']['date1']['k']:+.5f}")
axes[1].axis("off"); axes[1].text(0.05, 0.6, txt, fontsize=9, family="monospace", va="top")
axes[1].set_title("controls summary")
fig.tight_layout(); fig.savefig(os.path.join(OUT,"fig_controls.png"), dpi=130); plt.close(fig)
for f in sorted(os.listdir(OUT)):
    if f.endswith(".png"): print(f, os.path.getsize(os.path.join(OUT,f)), flush=True)
print("DONE figs", flush=True)
