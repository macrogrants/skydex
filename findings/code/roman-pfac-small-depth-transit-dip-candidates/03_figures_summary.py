"""Figures + summary: screen plane real vs controls, injection recovery,
folded curves for every passer (viewed by agent). Writes results/summary.txt
and results/injection_recovery.csv."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = "."; SRC = f"{ROOT}/work/muse_deepvar/results"; OUT = f"{ROOT}/work/muse_transits/results"
FIG = f"{ROOT}/work/muse_transits/figs"; os.makedirs(FIG, exist_ok=True)
lines = []
def say(s): print(s, flush=True); lines.append(str(s))

real = pd.read_csv(f"{OUT}/bls_real.csv"); scr = pd.read_csv(f"{OUT}/bls_scramble.csv"); inv = pd.read_csv(f"{OUT}/bls_inverted.csv")
inj = pd.read_csv(f"{OUT}/injections_bls.csv"); bright = pd.read_csv(f"{OUT}/bright_subset.csv")
try: vet = pd.read_csv(f"{OUT}/vet.csv")
except Exception: vet = pd.DataFrame()

n_bright = int((bright.bright_ok == 1).sum())
b = bright[bright.bright_ok == 1]
say(f"bright subset: n={n_bright} of {len(bright)} searchable-analysed rows; "
    f"mag158 {b.mag158.min():.2f}-{b.mag158.max():.2f}, med_dy max {b.med_dy.max():.5f}, med_dyt median {b.med_dyt.median():.5f}")
say(f"BLS grid: P 0.5-10 d in 3 bands, durations 0.02-0.64 d, df=1/(10T), objective snr; screen per RULES sec.4 (SNR>=7, 0.005<=depth<=0.15)")

# injection recovery
rec = inj.groupby(["depth_inj", "P_inj", "duty_inj"]).agg(
    n=("screen_pass", "size"), npass=("screen_pass", "sum"),
    nprec=("period_precise", "sum"), nharm=("harmonic", "sum")).reset_index()
rec["pass_frac"] = rec.npass/rec.n; rec["prec_frac"] = rec.nprec/rec.n
rec.to_csv(f"{OUT}/injection_recovery.csv", index=False)
say("\nINJECTION RECOVERY (frozen screen, duty 0.05):")
say(rec.to_string(index=False))

for name, df in [("real", real), ("scramble", scr), ("inverted", inv)]:
    say(f"{name}: n={len(df)} screen_pass={int(df.screen_pass.sum())} overlap_diag={int(df.overlap_diag.sum())} "
        f"maxSNR={df.snr_pow.max():.2f} p99SNR={df.snr_pow.quantile(0.99):.2f}")
    top = df.sort_values("snr_pow", ascending=False).head(8)
    for r in top.itertuples():
        say(f"  {name} rid{int(r.rid)} P={r.P_best:.3f} SNR={r.snr_pow:.1f} depth={r.depth:.4f} n_in={int(r.n_in)} ndates={int(r.n_dates_in)} pass={int(r.screen_pass)}")

dedup = {61772, 78397, 819559}
say(f"\npfaceclipse dedupe rids in bright subset: {[r for r in sorted(dedup) if r in set(bright.loc[bright.bright_ok==1,'rid'])]}")

if len(vet):
    say("\nVET:")
    say(vet.to_string(index=False))
else:
    say("\nVET: no passers (vet.csv empty)")

claim = vet[vet.claim_ready == 1] if len(vet) and "claim_ready" in vet else pd.DataFrame()
say(f"\nclaim_ready count: {len(claim)}")

# 95% limits from injection pass fractions (0 claim-ready context; per-depth pooled over P with min eff also stated)
say("\n95% LIMITS (Poisson <3.0 expected): fraction < 3/(N_bright*eff_pass) per config; inf if eff=0")
for r in rec.itertuples():
    eff = r.pass_frac
    lim = 3.0/(n_bright*eff) if eff > 0 else np.inf
    say(f" depth={r.depth_inj} P={r.P_inj} duty={r.duty_inj}: eff_pass={eff:.3f} eff_precise={r.prec_frac:.3f} fraction<{lim*100:.3f}% "
        f"({'pass-based' if np.isfinite(lim) else 'no constraint (eff=0)'})")

# figures
def scatter_panel(ax, df, label, color):
    ax.scatter(df.depth.clip(-0.05, 1.0), df.snr_pow.clip(upper=200), s=6, alpha=0.5, color=color, label=label)
fig, ax = plt.subplots(figsize=(7, 5))
scatter_panel(ax, scr, "scrambled", "tab:orange"); scatter_panel(ax, inv, "inverted", "tab:green"); scatter_panel(ax, real, "real", "tab:blue")
ax.axhline(7, color="k", lw=0.8); ax.axvline(0.005, color="k", lw=0.8); ax.axvline(0.15, color="k", lw=0.8)
ax.set_xlabel("BLS depth (fraction)"); ax.set_ylabel("BLS SNR power"); ax.set_title("Small-depth transit screen: real vs controls (bright subset)")
ax.legend(); fig.tight_layout(); fig.savefig(f"{FIG}/screen_plane.png", dpi=130); plt.close(fig)

fig, ax = plt.subplots(figsize=(8, 4.5))
for D, col in [(0.01, "tab:red"), (0.03, "tab:orange"), (0.10, "tab:blue")]:
    sub = rec[rec.depth_inj == D].sort_values("P_inj")
    ax.plot(sub.P_inj, sub.pass_frac, "o-", color=col, label=f"depth {D} pass")
    ax.plot(sub.P_inj, sub.prec_frac, "s--", color=col, alpha=0.6, label=f"depth {D} precise")
ax.set_xlabel("injected period (d)"); ax.set_ylabel("fraction of 150 stars")
ax.set_title("Injection recovery (duty 0.05) at frozen screen"); ax.set_ylim(-0.05, 1.05); ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig(f"{FIG}/injection_recovery.png", dpi=130); plt.close(fig)

# folded curves for every passer
passers = real[real.screen_pass == 1]
if len(passers):
    lc = pd.read_parquet(f"{SRC}/lightcurves.parquet")
    off = pd.read_csv(f"{SRC}/ensemble_offsets.csv")
    corr = {(r.date, r.filt): (r.offset if abs(r.offset) >= 0.02 else 0.0) for r in off.itertuples()}
    lc["c"] = [corr.get((d, f), 0.0) for d, f in zip(lc.date.values, lc.filt.values)]
    lc["fluxc"] = lc.flux.values/(1+lc.c.values); lc["errc"] = lc.err.values/(1+lc.c.values)
    med = lc.groupby(["rid", "filt"], observed=True)["fluxc"].transform("median")
    lc["y"] = lc.fluxc.values/med.values - 1.0; lc["dy"] = lc.errc.values/med.values
    jit = pd.read_csv(f"{SRC}/jitter.csv").set_index("filt")["jitter"].to_dict()
    lc["dyt"] = np.sqrt(lc.dy.values**2 + np.array([jit[x] for x in lc.filt.values])**2)
    groups = dict(tuple(lc.groupby("rid", observed=True)))
    n = len(passers)
    fig, axes = plt.subplots(n, 2, figsize=(10, 3.2*n), squeeze=False)
    for i, r in enumerate(passers.itertuples()):
        g = groups[int(r.rid)]
        ph = ((g.mjd.values - float(r.transit_time)) % float(r.P_best))/float(r.P_best)
        ph = np.where(ph > 0.5, ph-1, ph)
        for ax, xx in [(axes[i][0], ph), (axes[i][1], ph)]:
            ax.errorbar(xx, g.y.values, yerr=g.dyt.values, fmt=".", ms=3, alpha=0.7)
            half = float(r.duration)/float(r.P_best)/2
            ax.axvspan(-half, half, color="red", alpha=0.15)
            ax.axhline(0, color="k", lw=0.6); ax.axhline(-float(r.depth), color="r", lw=0.8)
        axes[i][0].set_xlim(-0.5, 0.5); axes[i][0].set_title(f"rid {int(r.rid)} P={r.P_best:.3f}d depth={r.depth:.4f} SNR={r.snr_pow:.1f}")
        axes[i][1].set_xlim(-3*float(r.duration)/float(r.P_best), 3*float(r.duration)/float(r.P_best))
        axes[i][0].set_ylabel("y (frac rel. flux)")
    fig.tight_layout(); fig.savefig(f"{FIG}/folded_curves.png", dpi=130); plt.close(fig)
    say(f"folded figure: {len(passers)} passer curves (viewed)")
else:
    say("folded figure: no passers; no folded curves (top-SNR diagnostics in summary lines above)")

with open(f"{OUT}/summary.txt", "w") as f: f.write("\n".join(lines) + "\n")
say("DONE03")
