import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = "work/muse_eclipticorphan"
stats = pd.read_csv(f"{OUT}/match_stats_by_stratum.csv")
shifts = pd.read_csv(f"{OUT}/shifted_rates.csv")
sel = pd.read_csv(f"{OUT}/select_counts.csv")
F = pd.read_csv(f"{OUT}/finalists.csv")

# Shifted summary aggregated (pooled over subfields x 4 shifts)
sh = shifts.groupby(["stratum"]).agg(n_orphan_shift_sum=("n_orphan_shift", "sum"),
                                     n_shift_parentrows=("n", "sum"),
                                     n_orphan_shift_min=("n_orphan_shift", "min"),
                                     n_orphan_shift_max=("n_orphan_shift", "max")).reset_index()
sh["shift_orphan_rate_pct"] = 100.0 * sh.n_orphan_shift_sum / sh.n_shift_parentrows
sh["n_orphan_shift_mean"] = sh.n_orphan_shift_sum / 4.0 * (len(shifts) / max(shifts.groupby("stratum").size().max(), 1)) / len(shifts.groupby("field").size()) if False else sh.n_orphan_shift_sum / 4.0
real = stats.groupby("stratum").agg(n=("n", "sum"), n_orphan1=("n_orphan1", "sum"),
                                    n_match03=("n_match03", "sum")).reset_index()
M = real.merge(sel[["stratum", "n_eligible"]], on="stratum", how="left").merge(sh, on="stratum", how="left")
M.to_csv(f"{OUT}/rates_summary.csv", index=False)
print(M.to_string())

# Fig1: orphan rate by stratum real vs shifted (shifted mean scaled by parents ratio approx: rates)
fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
order = ["S1", "S2", "S3", "S4", "FAINT"]
mm = M.set_index("stratum").reindex(order)
x = np.arange(len(order))
axes[0].bar(x - 0.2, mm.n_orphan1 / mm.n * 100, width=0.4, label="real orphan rate")
axes[0].bar(x + 0.2, mm.shift_orphan_rate_pct.values, width=0.4, label="shifted (+-30as) orphan rate pooled")
axes[0].set_xticks(x); axes[0].set_xticklabels(order)
axes[0].set_ylabel("% of parents"); axes[0].set_title("Orphan rate by mag stratum (best_ab)")
axes[0].legend(fontsize=8); axes[0].grid(axis="y", alpha=0.3)
axes[1].bar(x - 0.2, mm.n_match03 / mm.n * 100, width=0.4, label="real matched <=0.3as")
axes[1].set_xticks(x); axes[1].set_xticklabels(order)
axes[1].set_ylabel("% of parents"); axes[1].set_title("Gaia-matched fraction by stratum")
axes[1].legend(fontsize=8); axes[1].grid(axis="y", alpha=0.3)
for ax in axes:
    for i, v in enumerate(mm.n.values):
        ax.text(i, ax.get_ylim()[1] * 0.02, f"n={int(v)}", ha="center", fontsize=7)
fig.tight_layout(); fig.savefig(f"{OUT}/fig_rates.png", dpi=110); plt.close(fig)

# Fig2: sky positions of finalists (all subfields ineligible map) + subfield orphan counts
fig, axes = plt.subplots(1, 2, figsize=(11, 4.4))
ax = axes[0]
progcol = {1020: "tab:blue", 1083: "tab:red"}
for prog, g in F.groupby("prog"):
    ax.scatter(g.ra, g.dec, s=28, c=progcol.get(int(prog), "k"), label=f"prog {int(prog)} finalists")
ax.set_xlabel("RA deg"); ax.set_ylabel("Dec deg"); ax.set_title("Cap-40 finalist positions"); ax.legend(fontsize=8)
ax = axes[1]
per = stats.groupby("field").agg(n=("n", "sum"), orph=("n_orphan1", "sum")).reset_index()
per["rate"] = per.orph / per.n * 100
per = per.sort_values("rate")
ax.barh(np.arange(len(per)), per.rate.values)
ax.set_yticks(np.arange(len(per))); ax.set_yticklabels(per.field, fontsize=7)
ax.set_xlabel("bright+faint parent orphan rate %"); ax.set_title("Orphan rate per subfield"); ax.grid(axis="x", alpha=0.3)
fig.tight_layout(); fig.savefig(f"{OUT}/fig_positions.png", dpi=110); plt.close(fig)
print("figs done", os.path.getsize(f"{OUT}/fig_rates.png"), os.path.getsize(f"{OUT}/fig_positions.png"))
# compress montage under 150KB image staging limit (mechanics only; full-res kept as pixel_montage_full.png in work)
try:
    from PIL import Image
    mp = f"{OUT}/pixel_montage.png"
    if os.path.exists(mp) and os.path.getsize(mp) > 140000:
        shutil_copy = f"{OUT}/pixel_montage_full.png"
        if not os.path.exists(shutil_copy):
            import shutil as _sh; _sh.copy(mp, shutil_copy)
        im = Image.open(mp).convert("RGB")
        w = 1100; h = int(im.height * w / im.width)
        im.resize((w, h)).save(mp, optimize=True)
        print("montage compressed to", os.path.getsize(mp))
except Exception as e:
    print("montage compress skipped", repr(e))
