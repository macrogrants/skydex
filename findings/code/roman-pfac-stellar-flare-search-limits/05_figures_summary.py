"""Figures + numeric summary for muse_flare (RULES sec.9). Threads=1 FIRST."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = "."; OUT = f"{ROOT}/work/muse_flare/results"; FIG = f"{ROOT}/work/muse_flare/figs"
os.makedirs(FIG, exist_ok=True)
lc = pd.read_parquet(f"{OUT}/lc_norm.parquet")
ev = pd.read_csv(f"{OUT}/events_real.csv")
pix = pd.read_csv(f"{OUT}/pixel_check.csv")
lat = pd.read_csv(f"{OUT}/latent_check.csv")
inj = pd.read_csv(f"{OUT}/injection_summary.csv")

fig, axes = plt.subplots(2, 1, figsize=(10, 7), sharex=False)
for ax, r in zip(axes, ev[ev.candidate_screen == True].itertuples()):
    g = lc[lc.rid == r.rid].sort_values("mjd")
    for f, gf in g.groupby("filt", observed=True):
        ax.plot(gf.mjd.values - 61314.0, gf.y.values, ".", ms=4, alpha=0.7, label=str(f))
    ax.plot([r.mjd - 61314.0], [r.peak_y], "o", ms=11, mfc="none", mec="red", mew=2)
    ax.set_ylim(-1.2, max(2.6, r.peak_y * 1.2)); ax.set_ylabel("y (frac.)")
    ax.set_title(f"rid {int(r.rid)} peak {r.date} {r.filt} y={r.peak_y:.2f} (red circle); "
                 f"pixel frac={pix[pix.rid==r.rid].pixel_frac.iloc[0]:+.3f} -> FAIL", fontsize=10)
    ax.legend(fontsize=8, ncol=5); ax.grid(alpha=0.3)
axes[-1].set_xlabel("MJD - 61314 (2026-10-01 = 0)")
fig.tight_layout(); fig.savefig(f"{FIG}/lc_candidates.png", dpi=130); plt.close(fig)

star_hours = 4160399.0
lines = []
lines.append("MUSE_FLARE SUMMARY (frozen RULES 2026-12-13T02:02Z)")
lines.append(f"sample: 2649 searchable stars, {len(lc)} points in searched subset (328365 in full deepvar curves; 7 unsearchable stars excluded), 250 exposures, 12 nights, span 66.7d")
lines.append(f"star-hours (sum of per-star spans) = {star_hours:.0f}")
for mode in ("real", "scrambled", "inverted"):
    d = pd.read_csv(f"{OUT}/events_{mode}.csv")
    lines.append(f"{mode}: peak_events={len(d)} screen_pass={int(d.screen_pass.sum())} wild={int(d.wild_cell.sum())} "
                 f"candidates={int(d.candidate_screen.sum())} stars_with_peak={d.rid.nunique()}")
lines.append("per-candidate:")
for r in ev.itertuples():
    p = pix[(pix.rid == r.rid) & (pix.exp == r.exp)]
    lp = lat[(lat.rid == r.rid) & (lat.exp == r.exp)]
    pf = float(p.pixel_frac.iloc[0]) if len(p) and pd.notna(p.pixel_frac.iloc[0]) else np.nan
    lines.append(f" rid{int(r.rid)} {r.date} {r.filt} exp={r.exp} det={int(r.det)} mjd={r.mjd:.5f} peak_y={r.peak_y:.3f} z={r.peak_z:.1f} "
                 f"yaper={r.peak_yaper:.3f} n_elev={int(r.n_elev)} cellmed={r.cell_median_y:+.3f}(n{int(r.cell_n)}) wild={r.wild_cell} "
                 f"cand_screen={r.candidate_screen} shape={r.shape} aper_ok={r.aper_ok} pixel_frac={pf:+.3f} "
                 f"latent_rows={len(lp)} latent_status={';'.join(lp.status.astype(str))} max_lat_frac={lp.latent_frac_excess.max() if len(lp) else np.nan}")
lines.append("injections (150/config):")
for _, r in inj.iterrows():
    eff = float(r["mean"])
    lim_star = 3.0/(2649*eff) if eff > 0 else np.inf
    lim_sh = 3.0/(star_hours*eff) if eff > 0 else np.inf
    lines.append(f" {r['shape']} A={r['A']}: pass {int(r['sum'])}/{int(r['count'])} eff={eff:.3f} "
                 f"95% frac<{100*lim_star:.3f}% rate<{lim_sh:.3e}/star-hour (<{lim_sh*8766:.4f}/star-year)")
lines.append("claim-ready after screen+pixel+latent: 0")
txt = "\n".join(lines)
open(f"{OUT}/summary.txt", "w").write(txt + "\n")
print(txt)
print("DONE05")
