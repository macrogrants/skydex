"""Figures + headline summary numbers for muse_deepvar."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_k] = "1"
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = "."; OUT = f"{ROOT}/work/muse_deepvar/results"; FIG = f"{ROOT}/work/muse_deepvar/figs"
os.makedirs(FIG, exist_ok=True)
ls = pd.read_csv(f"{OUT}/ls_all.csv"); off = pd.read_csv(f"{OUT}/ensemble_offsets.csv")
scr = pd.read_csv(f"{OUT}/scrambles.csv"); inj_s = pd.read_csv(f"{OUT}/injections_sine.csv"); inj_e = pd.read_csv(f"{OUT}/injections_eclipse.csv")
vet = pd.read_csv(f"{OUT}/vet_diagnostics.csv")

# Fig1: ensemble offsets
fig, ax = plt.subplots(figsize=(9, 3.2))
piv = off.pivot(index="date", columns="filt", values="offset")
for j, f in enumerate(piv.columns):
    ax.scatter(np.arange(len(piv)) + (j-2)*0.12, piv[f].values*100, s=28, label=f)
ax.axhline(2, color="r", ls="--", lw=0.8); ax.axhline(-2, color="r", ls="--", lw=0.8); ax.axhline(0, color="k", lw=0.8)
ax.set_xticks(range(len(piv))); ax.set_xticklabels(piv.index, rotation=45, ha="right", fontsize=7)
ax.set_ylabel("ensemble offset (%)"); ax.set_title("PFAC 1084 per-(date,filter) ensemble offsets (median star flux/median - 1)", fontsize=9)
ax.legend(fontsize=7, ncol=5); fig.tight_layout(); fig.savefig(f"{FIG}/ensemble_offsets.png", dpi=110); plt.close(fig)

# Fig2: power vs amp
fig, ax = plt.subplots(figsize=(6.5, 4))
ax.scatter(ls.power, ls.amp, s=4, alpha=0.5, label=f"real ({len(ls)} stars, 0 pass)")
ax.scatter(scr.power, scr.amp, s=4, alpha=0.5, label=f"scrambles ({len(scr)})")
ax.axhline(0.15, color="r", ls="--", lw=1); ax.axvline(0.30, color="r", ls="--", lw=1)
for r in ls.nlargest(3, "amp").itertuples():
    ax.annotate(str(int(r.rid)), (r.power, r.amp), fontsize=7)
ax.set_yscale("log"); ax.set_xlabel("LS power (best peak)"); ax.set_ylabel("sine semi-amplitude (fractional)")
ax.set_title("Frozen screen plane: red lines are the frozen cuts", fontsize=9); ax.legend(fontsize=8); fig.tight_layout()
fig.savefig(f"{FIG}/power_amp.png", dpi=110); plt.close(fig)

# Fig3: folded diagnostics for top-amp stars
lc = pd.read_parquet(f"{OUT}/lightcurves.parquet")
med0 = lc.groupby(["rid", "filt"], observed=True)["flux"].transform("median"); lc["y"] = lc.flux.values/med0.values - 1
tops = [72628, 18560, 61772, 99675, 819559]
fig, axes = plt.subplots(2, 3, figsize=(11, 6))
handles = []
for ax, rid in zip(axes.ravel(), tops):
    g = lc[lc.rid == rid]; P = float(ls[ls.rid == rid].P_best.iloc[0])
    for f, gf in g.groupby("filt", observed=True):
        h = ax.errorbar((gf.mjd.values/P) % 1.0, gf.y.values, yerr=gf.err.values/gf.flux.values, fmt=".", ms=3, label=f, alpha=0.7)
        if not handles: handles.append((f, h))
    ax.set_title(f"rid {rid}  P={P:.3f} d", fontsize=9); ax.set_ylim(-1.2, 1.2); ax.set_xlabel("phase"); ax.set_ylabel("y")
axes.ravel()[5].axis("off")
axes.ravel()[5].legend([h for _, h in handles], [f for f, _ in handles], fontsize=9, loc="center", title="filter")
fig.suptitle("Phase-folded diagnostics for the five highest-amplitude stars (none passes the frozen screen)", fontsize=10)
fig.tight_layout(); fig.savefig(f"{FIG}/folded_diagnostics.png", dpi=110); plt.close(fig)

# Fig4: injection recovery
fig, axes = plt.subplots(1, 2, figsize=(10, 3.6))
for ax, (df, ttl) in zip(axes, [(inj_s, "Sinusoid injections: screen pass fraction"), (inj_e, "Eclipse (5% duty) injections: screen pass fraction")]):
    keys = sorted(df.A_inj.unique()); periods = sorted(df.P_inj.unique())
    for P in periods:
        vals = [df[(df.P_inj == P) & (df.A_inj == a)].screen_pass.mean() for a in keys]
        ax.plot(keys, vals, "o-", label=f"P={P:g} d")
    ax.set_xlabel("injected semi-amplitude / depth"); ax.set_ylabel("pass fraction"); ax.set_title(ttl, fontsize=9); ax.legend(fontsize=7)
fig.tight_layout(); fig.savefig(f"{FIG}/injection_recovery.png", dpi=110); plt.close(fig)

# Summary numbers
lines = []
def say(s): lines.append(str(s))
say(f"searched stars={len(ls)} screen passes={int(ls.screen_pass.sum())}")
say(f"amp>=0.15: {int((ls.amp>=0.15).sum())} (rids {sorted(ls[ls.amp>=0.15].rid.tolist())}); power>=0.30: {int((ls.power>=0.30).sum())}")
say(f"scrambles: n={len(scr)} passes={int(scr.screen_pass.sum())} maxpower={scr.power.max():.3f} p99power={scr.power.quantile(0.99):.3f} maxamp={scr.amp.max():.3f}")
for (P, A), g in inj_s.groupby(["P_inj", "A_inj"]):
    say(f"sine P={P:g} A={A:g}: pass {g.screen_pass.mean():.3f} precise {g.period_recovered.mean():.3f} (n={len(g)})")
for (P, A), g in inj_e.groupby(["P_inj", "A_inj"]):
    say(f"eclipse P={P:g} depth={A:g}: pass {g.screen_pass.mean():.3f} precise {g.period_recovered.mean():.3f} harmonic {g.harmonic_recovered.mean():.3f} (n={len(g)})")
say(f"vet diagnostics n={len(vet)}")
say(vet.to_string(index=False))
with open(f"{OUT}/summary.txt", "w") as f: f.write("\n".join(lines) + "\n")
print("\n".join(lines))
import glob, os as _o
for p in sorted(glob.glob(f"{FIG}/*.png")): print(p, _o.path.getsize(p))
