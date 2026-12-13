"""Figures + summary for muse_rcb (RULES frozen 2026-12-12).
Figs: screen_plane.png (deepest drop vs n deep dates, real/scramble/inverted),
injection_recovery.png, fade_lightcurves.png (passers).
Outputs summary.txt, injection_recovery.csv."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = "."; SRC = f"{ROOT}/work/muse_deepvar/results"; OUT = f"{ROOT}/work/muse_rcb/results"; FIG = f"{ROOT}/work/muse_rcb/figs"
os.makedirs(FIG, exist_ok=True)
real = pd.read_csv(f"{OUT}/screen_real.csv"); scr = pd.read_csv(f"{OUT}/screen_scramble.csv"); inv = pd.read_csv(f"{OUT}/screen_inverted.csv")
inj = pd.read_csv(f"{OUT}/injections_rcb.csv"); vet = pd.read_csv(f"{OUT}/vet.csv")
diag = pd.read_csv(f"{OUT}/diagnostics.csv")

def deepest(df): return -df["deepest_y_post"].fillna(0).values
fig, ax = plt.subplots(figsize=(7, 4.2))
for df, lab, col, mk in [(real, f"real pass={int(real.screen_pass.sum())}", "#257de0", "o"),
                         (scr, f"scrambled pass={int(scr.screen_pass.sum())}", "#e07b39", "x"),
                         (inv, f"inverted pass={int(inv.screen_pass.sum())}", "#2ca02c", "+")]:
    x = df["n_deep_dates_post"].values; y = deepest(df)
    m = y > 0
    ax.scatter(x[m], y[m], s=22, alpha=0.75, label=f"{lab} (deep stars shown)", marker=mk, color=col)
ax.axhline(0.5, color="k", ls="--", lw=1)
ax.set_xlabel("distinct deep dates after wild-cell removal (post)")
ax.set_ylabel("deepest drop  -min(y)  (fraction below per-filter median)")
ax.set_title("RCB fade screen: real vs controls (2,649 stars each)")
ax.legend(fontsize=8); ax.set_xlim(-0.3, 6.5); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig(f"{FIG}/screen_plane.png", dpi=150); plt.close(fig)

rec = inj.groupby(["nfade_dates", "depth_inj"]).agg(n=("screen_pass", "size"), npass=("screen_pass", "sum")).reset_index()
rec["eff"] = rec.npass/rec.n
rec.to_csv(f"{OUT}/injection_recovery.csv", index=False)
for nd in (2, 1):
    sub = rec[rec.nfade_dates == nd]
    N = 2649
    lims = []
    for _, r in sub.iterrows():
        lims.append(f"depth={r.depth_inj:.2f}: eff={r.eff:.3f} ({int(r.npass)}/{int(r.n)})" +
                    (f" 95% frac<{1-0.05**(1/(N*r.eff)):.4f}" if r.eff > 0 else " no finite limit"))
    print(f"nfade_dates={nd}: " + "; ".join(lims), flush=True)

fig, ax = plt.subplots(figsize=(7, 3.6))
for nd, col in [(2, "#257de0"), (1, "#e07b39")]:
    sub = rec[rec.nfade_dates == nd]
    ax.plot(sub.depth_inj, sub.eff, "o-", color=col, label=f"{nd}-date injected fade")
ax.set_xlabel("injected depth (fractional drop)"); ax.set_ylabel("fraction passing frozen screen")
ax.set_title("Fade injection recovery (150 constant stars per config)")
ax.set_ylim(-0.05, 1.05); ax.grid(alpha=0.3); ax.legend()
fig.tight_layout(); fig.savefig(f"{FIG}/injection_recovery.png", dpi=150); plt.close(fig)

# passer light curves
lc = pd.read_parquet(f"{SRC}/lightcurves.parquet")
off = pd.read_csv(f"{SRC}/ensemble_offsets.csv")
corr = {(r.date, r.filt): (r.offset if abs(r.offset) >= 0.02 else 0.0) for r in off.itertuples()}
lc["c"] = [corr.get((d, f), 0.0) for d, f in zip(lc.date.values, lc.filt.values)]
lc["fluxc"] = lc.flux.values/(1+lc.c.values)
med = lc.groupby(["rid", "filt"], observed=True)["fluxc"].transform("median")
lc["y"] = lc.fluxc.values/med.values - 1.0
filts = ["f087", "f106", "f129", "f158", "f184"]; cols = {"f087": "#d62728", "f106": "#ff7f0e", "f129": "#2ca02c", "f158": "#257de0", "f184": "#9467bd"}
rids = sorted(vet.rid.unique().tolist())
fig, axes = plt.subplots(len(rids), 1, figsize=(9, 2.2*len(rids)), sharex=True)
if len(rids) == 1: axes = [axes]
for ax, rid in zip(axes, rids):
    g = lc[lc.rid == rid]
    for fl in filts:
        gf = g[g.filt == fl]
        if len(gf): ax.scatter(gf.mjd, gf.y, s=10, label=fl, color=cols[fl])
    ax.axhline(-0.5, color="k", ls="--", lw=1)
    v = vet[vet.rid == rid].iloc[0]
    ax.set_title(f"rid {rid} AB158={v.AB158:.2f} tier {v.colour_tier}/{v.mag_tier} deepest_y={v.deepest_y_post:.3f} claim_ready={int(v.claim_ready)} fail={v.fail_reasons}", fontsize=9)
    ax.set_ylabel("y"); ax.grid(alpha=0.3); ax.set_ylim(-1.1, 1.2)
axes[-1].set_xlabel("MJD"); axes[0].legend(ncol=5, fontsize=8)
fig.tight_layout(); fig.savefig(f"{FIG}/fade_lightcurves.png", dpi=150); plt.close(fig)

lines = []
lines.append("MUSE_RCB SUMMARY (frozen RULES 2026-12-12; screen sec.3 after sec.4 wild-cell removal)")
lines.append(f"verified sample: 2649 searchable stars (2656 sample, 328365 points, 250 exposures, 12 nights)")
tc = pd.read_csv(f"{OUT}/tier_counts.csv", index_col=0)
lines.append("tier counts (colour x mag):\n" + tc.to_string())
nW = int(((real.colour_tier == "W")).sum())
lines.append(f"tier W stars: {nW}; tier M: {int((real.colour_tier=='M').sum())}; R: {int((real.colour_tier=='R').sum())}; B: {int((real.colour_tier=='B').sum())}; unknown: {int((real.colour_tier=='unknown').sum())}")
for lab, df in [("real", real), ("scramble", scr), ("inverted", inv)]:
    lines.append(f"{lab}: n={len(df)} screen_pass={int(df.screen_pass.sum())} rawdeep_stars={int((df.n_deep_raw>0).sum())} "
                 f"postdeep_stars={int((df.n_deep_post>0).sum())} pass_rids={sorted(df.loc[df.screen_pass==1,'rid'].astype(int).tolist())}")
lines.append(f"single-date/deep diagnostics (real, raw deep>=1): {len(diag)} stars; of these screen_pass={int(diag.screen_pass.sum())}")
lines.append("depth tiers among real raw-deep stars (deepest_y_raw): "
             f"drop 0.50-0.75: {int((( -diag.deepest_y_raw>=0.50)&(-diag.deepest_y_raw<0.75)).sum())}, "
             f"0.75-0.90: {int(((-diag.deepest_y_raw>=0.75)&(-diag.deepest_y_raw<0.90)).sum())}, "
             f">0.90: {int((-diag.deepest_y_raw>=0.90).sum())}")
lines.append(f"injections: two-date depth0.50 eff={float(rec[(rec.nfade_dates==2)&(rec.depth_inj==0.50)].eff.iloc[0]):.3f}; "
             f"depth0.75 eff={float(rec[(rec.nfade_dates==2)&(rec.depth_inj==0.75)].eff.iloc[0]):.3f}; "
             f"depth0.90 eff={float(rec[(rec.nfade_dates==2)&(rec.depth_inj==0.90)].eff.iloc[0]):.3f}; "
             f"one-date eff={float(rec[rec.nfade_dates==1].eff.max()):.3f} (by construction F1 fails)")
for nd in (2, 1):
    sub = rec[rec.nfade_dates == nd]
    for _, r in sub.iterrows():
        if r.eff > 0:
            lines.append(f"95% limit nfade={nd} depth={r.depth_inj:.2f}: frac<{1-0.05**(1/(2649*r.eff)):.5f} (N=2649, eff={r.eff:.3f}); tierW N={nW}: frac<{1-0.05**(1/(nW*r.eff)):.5f}")
        else:
            lines.append(f"95% limit nfade={nd} depth={r.depth_inj:.2f}: no finite limit (eff=0)")
lines.append("VET (passers):")
for r in vet.itertuples():
    lines.append(f" rid{int(r.rid)} ra={r.ra:.5f} dec={r.dec:.5f} AB158={r.AB158:.2f} C1={r.C_087_158:.3f} tier={r.colour_tier}/{r.mag_tier} "
                 f"ndeep={int(r.n_deep_post)} dates={r.deep_dates_post} filts={r.deep_filts_post} deepest={r.deepest_y_post:.3f} "
                 f"contra={r.contradicted_dates if isinstance(r.contradicted_dates, str) else ''} uncontra_dates={int(r.n_uncontradicted_deep_dates)} base_med={r.base_med_nondeep:.4f} base_mad={r.base_mad_nondeep:.4f} "
                 f"lodo_n={int(r.lodo_n_deep)} lodo_dates={int(r.lodo_n_dates)} nscr50_pass={int(r.nscr50_pass)} raw_pass={int(r.raw_flux_pass)} "
                 f"pixel={r.pixel_pass} pixel_frac={r.pixel_frac} pixel_expdrop={r.pixel_expected_drop} cent={r.cent_off_arcsec} "
                 f"latent_fail={int(r.latent_fail_points)} latent_maxfrac={r.latent_max_frac} hard_dedupe={int(r.hard_dedupe)} claim={int(r.claim_ready)} reasons={r.fail_reasons}")
lines.append(f"claim_ready total: {int(vet.claim_ready.sum())}")
txt = "\n".join(lines) + "\n"
open(f"{OUT}/summary.txt", "w").write(txt)
print(txt)
