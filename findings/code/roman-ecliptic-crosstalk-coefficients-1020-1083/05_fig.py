import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
"""05 figures: (a) main per-pair coefficient figure per stratum x family;
(b) stamps for the strongest pair per stratum x family (source / victim / shift);
(c) planted recovered-vs-injected. Images written to skydex/.../assets/."""
import sys, os, glob
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from calio import read_cal
from loadgate import gate

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
W = os.path.join(ROOT, "work", "muse_eclipticcrosstalk") + "/"
AFIG = os.path.join(ROOT, "skydex", "muse_eclipticcrosstalk", "assets") + "/"
os.makedirs(AFIG, exist_ok=True)
P = pd.read_csv(W + "pairs.csv")
P = P[P.subset == "all"]
STRATA = ("S120", "S307", "S294")

fig, axes = plt.subplots(2, 3, figsize=(11, 6.5), sharey=False)
for j, stratum in enumerate(STRATA):
    # INTRA
    ax = axes[0, j]
    g = P[(P.stratum == stratum) & (P.family == "INTRA") & (P.n >= 25)]
    for kind, col, mk in (("same", "#2471a3", "o"), ("mirror", "#c0392b", "s")):
        gg = g[g.kind == kind]
        det = gg[gg.detected.astype(bool)]; und = gg[~gg.detected.astype(bool)]
        ax.plot(und.chan_sep + np.random.default_rng(7).normal(0, 0.12, len(und)), und.med, mk, color=col, ms=3, alpha=0.55)
        if len(det): ax.plot(det.chan_sep, det.med, mk, color=col, ms=6, mfc="none", mew=1.2)
    ax.axhline(0, color="k", lw=0.8); ax.grid(alpha=.3)
    ax.set_title(f"{stratum} INTRA (open=detected)", fontsize=10)
    ax.set_xlabel("channel separation |c-c0|"); ax.set_ylabel("median coefficient")
    # INTER
    ax = axes[1, j]
    g = P[(P.stratum == stratum) & (P.family == "INTER") & (P.n >= 25)]
    trs = ["same", "flipx", "flipy", "flipboth"]
    for ti, trn in enumerate(trs):
        gg = g[g.kind == trn]
        det = gg[gg.detected.astype(bool)]; und = gg[~gg.detected.astype(bool)]
        ax.plot(ti + np.random.default_rng(8).normal(0, 0.12, len(und)), und.med, "o", color="#2471a3", ms=3, alpha=0.55)
        if len(det): ax.plot(ti, det.med, "o", color="#c0392b", ms=7, mfc="none", mew=1.2)
    ax.axhline(0, color="k", lw=0.8); ax.set_xticks(range(4)); ax.set_xticklabels(trs, fontsize=8); ax.grid(alpha=.3)
    ax.set_title(f"{stratum} INTER (open red=detected)", fontsize=10)
    ax.set_xlabel("transform"); ax.set_ylabel("median coefficient")
fig.tight_layout()
fig.savefig(AFIG + "crosstalk_pairs.png", dpi=100)
print("fig main bytes", os.path.getsize(AFIG + "crosstalk_pairs.png"), flush=True)
plt.close(fig)

# planted
pf = W + "planted_proof.csv"
if os.path.exists(pf):
    Pl = pd.read_csv(pf)
    if len(Pl):
        fig, ax = plt.subplots(figsize=(5.5, 4.5))
        lim = max(abs(Pl.coeff_injected.max()), abs(Pl.coeff_injected.min())) * 1.4
        ax.plot([-lim, lim], [-lim, lim], "k--", lw=1)
        for kind, col in (("intra_same", "#2471a3"), ("intra_mirror", "#c0392b"), ("inter_flipx", "#1e8449")):
            gg = Pl[Pl.kind == kind]
            if len(gg): ax.plot(gg.coeff_injected, gg.coeff_recovered, "o", color=col, ms=7, label=kind)
        ax.axhline(0, color="k", lw=0.6); ax.axvline(0, color="k", lw=0.6); ax.grid(alpha=.3)
        ax.set_xlabel("injected coefficient"); ax.set_ylabel("recovered coefficient")
        ax.set_title("Planted crosstalk recovery", fontsize=11); ax.legend(fontsize=9)
        fig.tight_layout(); fig.savefig(AFIG + "planted.png", dpi=100)
        print("fig planted bytes", os.path.getsize(AFIG + "planted.png"), flush=True)
        plt.close(fig)

# stamps: strongest |med|/se pair per stratum x family among n>=25
chunks = sorted(glob.glob(W + "chunks/*.csv"))
M = pd.concat([pd.read_csv(c, dtype={"prog": str, "exp": str}) for c in chunks], ignore_index=True)
def stamp(prog, exp, filt, det, x, y):
    gate()
    arr, meta = read_cal(f"roman/public/{prog}/L2/{exp}_wfi{int(det):02d}_{filt}_cal.asdf", names=("data",), nchunk=3)
    data = arr["data"].astype(float) * float(meta["njy_per_pix"]); del arr
    ix, iy = int(round(x)), int(round(y))
    return data[iy-12:iy+13, ix-12:ix+13]

chosen = []
for stratum in STRATA:
    for fam in ("INTRA", "INTER"):
        g = P[(P.stratum == stratum) & (P.family == fam) & (P.n >= 25)].copy()
        if len(g) == 0: continue
        g["score"] = np.abs(g.med / g.se.replace(0, np.nan))
        top = g.sort_values("score", ascending=False).iloc[0]
        # Amendment A1 QA-clean candidate rows only
        qa = (M.source_peak >= 5000) & (M.source_flux02 >= 20000) & ((M.source_flux02 / M.source_kron) >= 0.02)
        cand = M[qa & (M.stratum == stratum) & (M.family == fam) & (M.pair == top.pair) & (M.victim_ndq == 0)]
        if len(cand) == 0: continue
        cand = cand.assign(d=np.abs(cand.coeff - top.med)).sort_values("d")
        r = cand.iloc[0]
        chosen.append((stratum, fam, top, r))
        print("stamp choice", stratum, fam, top.pair, "detected", bool(top.detected), "source", int(r.source_id), flush=True)

if chosen:
    fig, axes = plt.subplots(len(chosen), 3, figsize=(9, 2.1*len(chosen)))
    if len(chosen) == 1: axes = [axes]
    for i, (stratum, fam, top, r) in enumerate(chosen):
        dettxt = "DETECTED" if bool(top.detected) else "not detected"
        items = [(f"source wfi{int(r.source_det):02d}", str(r.prog), str(r.exp), str(r.filt), int(r.source_det), int(r.sx), int(r.sy)),
                 (f"victim {r.pair}", str(r.prog), str(r.exp), str(r.filt), int(r.victim_det), int(r.vx), int(r.vy)),
                 ("shift control +37,-29", str(r.prog), str(r.exp), str(r.filt), int(r.victim_det), int(r.vx)+37, int(r.vy)-29)]
        for j, (lab, prog, exp, filt, det, x, y) in enumerate(items):
            st = stamp(prog, exp, filt, det, x, y)
            ax = axes[i, j]
            vmax = np.nanpercentile(st, 99.5)
            if j > 0: vmax = max(vmax, 50.0)
            ax.imshow(st, cmap="inferno", vmin=np.nanpercentile(st, 5), vmax=vmax, origin="lower")
            ax.plot([12], [12], marker="+", color="cyan", ms=9, mew=1.5)
            ax.set_title(lab[:52], fontsize=7); ax.set_xticks([]); ax.set_yticks([])
        axes[i, 1].set_xlabel(f"{stratum} {fam} pair med {top.med:.2e} ({dettxt}); this source coeff {r.coeff:.2e}", fontsize=7)
    fig.tight_layout()
    fig.savefig(AFIG + "crosstalk_stamps.png", dpi=80)
    print("fig stamps bytes", os.path.getsize(AFIG + "crosstalk_stamps.png"), flush=True)
print("DONE figs", flush=True)
