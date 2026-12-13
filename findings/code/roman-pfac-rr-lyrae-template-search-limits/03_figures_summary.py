"""Figures+summary (RULES sec.10): screen plane, injection recovery, folded curves."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
ROOT = "."; SRC = f"{ROOT}/work/muse_deepvar/results"; OUT = f"{ROOT}/work/muse_rrpfsc/results"; FIG = f"{ROOT}/work/muse_rrpfsc/figs"; os.makedirs(FIG, exist_ok=True)
lines = []
def say(s): print(s, flush=True); lines.append(str(s))
real = pd.read_csv(f"{OUT}/screen_real.csv"); scr = pd.read_csv(f"{OUT}/screen_scramble.csv"); inv = pd.read_csv(f"{OUT}/screen_inverted.csv"); inj = pd.read_csv(f"{OUT}/injections_rr.csv")
ls = pd.read_csv(f"{SRC}/ls_all.csv")
for nm, d in [("real", real), ("scramble", scr), ("inverted", inv)]:
    say(f"{nm}: n={len(d)} pass={int(d.screen_pass.sum())} nocolour={int(d.pass_nocolour.sum())} colour_pass={int(d.colour_pass.sum())} "
        f"n_screen template={int(d.snr.notna().sum())} max_snr={d.snr.max() if d.snr.notna().any() else float('nan'):.1f} "
        f"ab_any_snr_max={d.ab_any_snr.max():.1f} c_any_snr_max={d.c_any_snr.max():.1f} ab_any_a_max={d.ab_any_a.max():.3f} c_any_a_max={d.c_any_a.max():.3f}")
    if int(d.screen_pass.sum()):
        say(" passers: " + "; ".join(f"rid{int(r.rid)}({r.ra:.5f},{r.dec:.5f}) {r.kind} P{r.P:.5f} a{r.a:.3f} SNR{r.snr:.1f}" for r in d[d.screen_pass == 1].itertuples()))
    if int(d.pass_nocolour.sum()):
        say(" nocolour passers: " + "; ".join(f"rid{int(r.rid)} {r.kind} P{r.P:.5f} a{r.a:.3f} SNR{r.snr:.1f} colours({r.c087_158:.2f},{r.c129_158:.2f},{r.c158_184:.2f})" for r in d[d.pass_nocolour == 1].itertuples()))
# sine comparison
lsrr = ls[(ls.P_best >= 0.2) & (ls.P_best <= 1.0)]
say(f"deepvar sine screen restricted P0.2-1.0: pass={int(lsrr.screen_pass.sum())}/{len(lsrr)} amp>=0.15&in-range={int(((lsrr.amp>=0.15)).sum())}")
# injection recovery
g = inj.groupby(["shape", "scls", "P_inj", "a_inj"]).agg(
    n=("screen_pass", "size"), npass=("screen_pass", "sum"), nnocol=("pass_nocolour", "sum"),
    nany=("snr", lambda s: int(s.notna().sum()))).reset_index()
inj["pass_precise"] = ((inj.screen_pass == 1) & (inj.precise == 1)).astype(int)
inj["nocol_precise"] = ((inj.pass_nocolour == 1) & (inj.precise == 1)).astype(int)
gp = inj.groupby(["shape", "scls", "P_inj", "a_inj"])[["pass_precise", "nocol_precise"]].sum().reset_index()
g = g.merge(gp, on=["shape", "scls", "P_inj", "a_inj"])
g["eff_pass"] = g.npass/g.n; g["eff_nocol"] = g.nnocol/g.n; g["eff_pass_precise"] = g.pass_precise/g.n; g["eff_nocol_precise"] = g.nocol_precise/g.n
g.to_csv(f"{OUT}/injection_recovery.csv", index=False); say("\nINJECTION RECOVERY:"); say(g.to_string(index=False))
nclaim = 0
try:
    v = pd.read_csv(f"{OUT}/vet.csv"); nclaim = int(v.claim_ready.sum()) if len(v) else 0
    say(f"\nvet claim_ready={nclaim} targets={len(v)}")
    if len(v): say(v.to_string(index=False))
except Exception as e:
    say(f"vet unreadable {e!r}")
N_COL = int(real.colour_pass.sum())
if nclaim == 0:
    say(f"\n95% upper limits (0 claim-ready): 1-0.05^(1/(N_colourpass*eff)), N_colourpass={N_COL}; eff=headline pass incl colour; eff=0 => no finite limit")
    for r in g.itertuples():
        eff = r.eff_pass
        lim = (1-0.05**(1/(N_COL*eff))) if eff > 0 else np.inf
        say(f" shape={r.shape} P={r.P_inj} a={r.a_inj}: eff_nocol={r.eff_nocol:.3f} eff_pass(colour)={eff:.3f} eff_pass_precise={r.eff_pass_precise:.3f} limit_frac={lim:.6f} ({lim*100:.3f}%)")
# figs
fig, ax = plt.subplots(figsize=(7, 5))
for d, lab, col, mk in [(scr, "scramble", "tab:orange", "x"), (inv, "inverted", "tab:green", "^"), (real, "real", "tab:blue", ".")]:
    dd = d[np.isfinite(d.a)]
    ax.scatter(dd.a, dd.snr, s=28 if lab != "real" else 14, c=col, marker=mk, alpha=0.6, label=f"{lab} pass={int(d.screen_pass.sum())}")
ax.axhline(12, color="k", ls="--", lw=1); ax.axvline(0.08, color="k", ls=":", lw=1); ax.axvline(0.12, color="k", ls="--", lw=1)
ax.set_xlabel("screen-template amplitude a (class cut: RRab 0.12 dashed, RRc 0.08 dotted)"); ax.set_ylabel("template SNR")
ax.set_title("RR template screen plane: real vs controls (SNR cut dashed)"); ax.legend(fontsize=8); fig.tight_layout(); fig.savefig(f"{FIG}/screen_plane.png", dpi=150); plt.close(fig)
fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
for ax, scls in zip(axes, ["ab", "c"]):
    sub = g[(g['scls'] == scls) & (g['shape'] == scls)]
    for Pi, col in zip(sorted(sub.P_inj.unique()), ["tab:blue", "tab:orange", "tab:green"]):
        ss = sub[sub.P_inj == Pi].sort_values("a_inj")
        ax.plot(ss.a_inj, ss.eff_nocol, "o-", color=col, label=f"P={Pi} template-only")
        ax.plot(ss.a_inj, ss.eff_pass, "s--", color=col, label=f"P={Pi} +colour")
    ax.set_xlabel("injected a"); ax.set_title(f"{'RRab' if scls=='ab' else 'RRc'} search-template injections"); ax.set_ylim(-0.05, 1.05); ax.grid(alpha=0.3); ax.legend(fontsize=7)
axes[0].set_ylabel("fraction of 150 injections"); fig.suptitle("RR injection recovery vs amplitude"); fig.tight_layout(); fig.savefig(f"{FIG}/injection_recovery.png", dpi=150); plt.close(fig)
# folded curves: passers, else top diagnostics by a (screen template), plus any_any amplitude tops
lc = pd.read_parquet(f"{SRC}/lightcurves.parquet"); off = pd.read_csv(f"{SRC}/ensemble_offsets.csv")
corr = {(r.date, r.filt): (r.offset if abs(r.offset) >= 0.02 else 0.0) for r in off.itertuples()}
lc["c"] = [corr.get((d, f), 0.0) for d, f in zip(lc.date.values, lc.filt.values)]; lc["fluxc"] = lc.flux.values/(1+lc.c.values)
med = lc.groupby(["rid", "filt"], observed=True)["fluxc"].transform("median"); lc["y"] = lc.fluxc.values/med.values - 1.0
TREF = float(lc.mjd.min())
_u = np.linspace(0, 1, 10000, endpoint=False); _s = np.sin(2*np.pi*_u)+0.20*np.sin(4*np.pi*_u-0.7)
C_MEAN = float(_s.mean()); C_HALF = float((_s.max()-_s.min())/2)
def template_h(u, kind):
    if kind == "ab": return np.where(u < 0.18, -1.0+(2.0/0.18)*u, 1.0-(2.0/0.82)*(u-0.18))
    return (np.sin(2*np.pi*u)+0.20*np.sin(4*np.pi*u-0.7)-C_MEAN)/C_HALF
show = real[real.screen_pass == 1].sort_values("snr", ascending=False); lab = "passer"
if len(show) == 0:
    show = real[real.snr.notna()].sort_values("a", ascending=False).head(6); lab = "DIAGNOSTIC top-a screen templates (not passers)"
say(f"\nfolded figure: {len(show)} curves ({lab})")
if len(show):
    cols = {"f087": "tab:blue", "f106": "tab:orange", "f129": "tab:green", "f158": "tab:red", "f184": "tab:purple"}
    fig, axes = plt.subplots(len(show), 1, figsize=(9, 2.8*len(show)), squeeze=False)
    for ax, r in zip(axes[:, 0], show.itertuples()):
        gg = lc[lc.rid == r.rid].copy()
        gg["phi"] = ((gg.mjd.values-TREF)*float(r.f if hasattr(r, 'f') else 1.0/float(r.P)) + float(r.shift)) % 1.0 if np.isfinite(r.P) else np.nan
        # r has no f column in screen csv? P present; use 1/P
        gg["phi"] = ((gg.mjd.values-TREF)/float(r.P) + float(r.shift)) % 1.0
        for f, sub in gg.groupby("filt"):
            ax.scatter(sub.phi, sub.y, s=12, c=cols.get(str(f), "k"), alpha=0.7, label=str(f))
        uu = np.linspace(0, 1, 400); ax.plot(uu, float(r.c0)+float(r.a)*template_h(uu, str(r.kind)), color="k", lw=1.2, label="best template")
        ax.set_xlim(0, 1); ax.set_xlabel("template phase"); ax.set_ylabel("y=flux/med-1")
        ax.set_title(f"rid {int(r.rid)} {r.kind} P={float(r.P):.5f} a={float(r.a):.3f} SNR={float(r.snr):.1f} pass={int(r.screen_pass)} nocol={int(r.pass_nocolour)} colour={int(r.colour_pass)} [{lab}]", fontsize=9); ax.legend(fontsize=7, ncol=3)
    fig.tight_layout(); fig.savefig(f"{FIG}/folded_curves.png", dpi=150); plt.close(fig)
with open(f"{OUT}/summary.txt", "w") as f: f.write("\n".join(lines)+"\n")
say("DONE03")
