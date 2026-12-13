"""Figures + summary (RULES sec.9). Screen plane, injection recovery,
folded curves for passers + top diagnostics (for viewing)."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import sys
sys.path.insert(0, "./code/muse_deltasct")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from dslib import OUT, NEVER_CLAIM

FIG = "./work/muse_deltasct/figs"
os.makedirs(FIG, exist_ok=True)
ls = pd.read_csv(f"{OUT}/ls_shard0.csv")

# screen plane
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.scatter(ls.power, ls.amp, s=3, alpha=0.5, label=f"searched N={len(ls)}")
p = ls[ls.screen_pass == 1]
if len(p): ax.scatter(p.power, p.amp, s=40, color="red", label=f"screen pass N={len(p)}")
ax.axhline(0.04, color="k", lw=0.8); ax.axvline(0.30, color="k", lw=0.8)
ax.set_xlabel("LS power (0.02-0.30 d grid)"); ax.set_ylabel("semi-amplitude A (fractional)")
ax.set_title("muse_deltasct screen plane"); ax.legend(); ax.set_xlim(0, 1)
fig.tight_layout(); fig.savefig(f"{FIG}/screen_plane.png", dpi=130); plt.close(fig)

# injection recovery
try:
    inj = pd.read_csv(f"{OUT}/injections.csv")
    piv = inj.groupby(["P_inj", "A_inj"]).agg(screen=("screen_pass", "mean"),
                                              repl=("replication_screen_pass", "mean"),
                                              precise=("period_recovered", "mean")).reset_index()
    piv.to_csv(f"{OUT}/injection_recovery.csv", index=False)
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.8), sharey=True)
    for ax, col, lab in [(axes[0], "screen", "screen pass"), (axes[1], "repl", "screen+replication")]:
        for Aval, g in piv.groupby("A_inj"):
            ax.plot(g.P_inj, g[col], marker="o", label=f"A={Aval}")
        ax.set_xlabel("injected P (d)"); ax.set_title(lab); ax.set_ylim(-0.05, 1.05); ax.legend()
    axes[0].set_ylabel("recovery fraction")
    fig.suptitle("sinusoid injections into real curves (150 stars)")
    fig.tight_layout(); fig.savefig(f"{FIG}/injection_recovery.png", dpi=130); plt.close(fig)
except Exception as e:
    print(f"injection figure skipped: {e}", flush=True)

# folded curves: passers + top diagnostics by power among amp>=0.04
lc = pd.read_parquet(f"{OUT}/lightcurves_processed.parquet")
prim = lc[lc.primary]
vet = pd.read_csv(f"{OUT}/vet_passers.csv") if os.path.exists(f"{OUT}/vet_passers.csv") else pd.DataFrame()
show = ls[ls.screen_pass == 1].copy()
show["kind"] = "passer"
diag = ls[(ls.screen_pass == 0) & (ls.amp >= 0.04)].sort_values("power", ascending=False).head(10).copy()
diag["kind"] = "diagnostic"
show = pd.concat([show, diag])
if len(show):
    ncol = 2; nrow = int(np.ceil(len(show)/ncol))
    fig, axes = plt.subplots(nrow, ncol, figsize=(9, 2.7*nrow), squeeze=False)
    for ax, (_, r) in zip(axes.flat, show.iterrows()):
        g = prim[prim.rid == int(r.rid)]
        ph = (g.mjd.values/float(r.P_best)) % 1.0
        for f, gf in g.groupby("filt", observed=True):
            pf = (gf.mjd.values/float(r.P_best)) % 1.0
            ax.scatter(pf, gf.y.values, s=6, alpha=0.7, label=f)
            ax.scatter(pf+1, gf.y.values, s=6, alpha=0.3)
        ax.set_xlim(0, 2); ax.axhline(0, color="k", lw=0.7)
        extra = ""
        if len(vet):
            v = vet[vet.rid == int(r.rid)]
            if len(v):
                v = v.iloc[0]
                extra = f" repN={int(v.n_nights_rep)} repF={int(v.n_filts_rep)}"
        ax.set_title(f"{r.kind[:4]} rid {int(r.rid)} P={float(r.P_best):.3f}d pow={float(r.power):.2f} A={float(r.amp):.3f}{extra}", fontsize=8)
        ax.set_ylabel("y"); ax.set_xlabel("phase (2 cycles)")
    for ax in axes.flat[len(show):]: ax.axis("off")
    fig.tight_layout(); fig.savefig(f"{FIG}/folded_curves.png", dpi=70); plt.close(fig)
    print(f"folded figure: {len(show)} objects", flush=True)

# summary numbers
lines = []
scr = pd.read_csv(f"{OUT}/scrambles.csv") if os.path.exists(f"{OUT}/scrambles.csv") else None
lines.append(f"searched={len(ls)} screen_pass={int(ls.screen_pass.sum())}")
lines.append(f"amp>=0.04: {int((ls.amp>=0.04).sum())}; power>=0.30: {int((ls.power>=0.30).sum())}; both: {int(((ls.amp>=0.04)&(ls.power>=0.30)).sum())}")
if scr is not None and len(scr):
    lines.append(f"scrambles n={len(scr)} passes={int(scr.screen_pass.sum())} maxpower={scr.power.max():.3f} maxamp={scr.amp.max():.3f}")
if os.path.exists(f"{OUT}/injection_recovery.csv"):
    rec = pd.read_csv(f"{OUT}/injection_recovery.csv")
    for _, r in rec.iterrows():
        lines.append(f"inj P={r.P_inj} A={r.A_inj}: screen={r['screen']:.3f} screen+repl={r.repl:.3f} precise={r.precise:.3f}")
print("\n".join(lines), flush=True)
with open(f"{OUT}/summary.txt", "w") as fh: fh.write("\n".join(lines) + "\n")
print("DONE06")
