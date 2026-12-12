#!/usr/bin/env python
"""Step 8 (task 1): map of the program-1055 data: visits, cadence, pointing, detectors versus cluster
centre, reference stars, quality stars, flux-type choice, precision versus magnitude, saturation.
Outputs (work/m13/results/): datamap_visits.csv, datamap_sets.csv, precision_vs_mag.csv, datamap.txt, precision.png
"""
import os, sys, glob
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from common import *
RES = os.path.join(WORK, "results"); SEARCH = os.path.join(WORK, "search"); LC = os.path.join(WORK, "lc")
out = open(os.path.join(RES, "datamap.txt"), "w")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); out.write(s + "\n")
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500)
e = pd.read_csv(os.path.join(INDEX, "exposures_1055.csv"))
e["obs"] = e.exp.str[:17]
g = e.groupby(["obs", "filt"]).agg(n_exp=("exp", "size"), start=("start", "min"), last=("start", "max"), exptime=("exptime", "median"), dither=("dither", "first"),
                                   ra_ref=("ra_ref", "median"), dec_ref=("dec_ref", "median"), roll=("roll_ref", "median")).reset_index()
g.to_csv(os.path.join(RES, "datamap_visits.csv"), index=False)
say("Program 1055 exposures by observation and filter:"); say(g.to_string())
ts = load_exposures()
for d in (0, 1):
    x = ts[ts.date == d]; dt = np.diff(x.mjd_mid.values) * 86400
    say(f"\ndate {d}: {len(x)} F146 time-series exposures, {x.start.min()} to {x.start.max()} UT, span {(x.mjd_mid.max() - x.mjd_mid.min()) * 24:.2f} h, "
        f"exposure {x.exptime.median():.1f} s, cadence median {np.median(dt):.1f} s (max gap {dt.max():.0f} s), roll {x.roll_ref.median():.2f} deg")
rows = []
for f in sorted(glob.glob(os.path.join(SEARCH, "*_stars.parquet"))):
    s = pd.read_parquet(f); det, date = s.det.iloc[0], int(s.date.iloc[0])
    inf = pd.read_csv(os.path.join(LC, f"{det}_d{date}_exposures.csv")); ep = pd.read_csv(os.path.join(SEARCH, f"{det}_d{date}_epochs.csv"))
    q = s[s.qual]
    r = np.hypot((q.ra - M13_RA) * np.cos(np.radians(M13_DEC)), q.dec - M13_DEC) * 60
    rows.append(dict(det=det, date=date, n_ref=len(s), n_quality=len(q), r_med_arcmin=float(r.median()) if len(q) else np.nan, r_min_arcmin=float(r.min()) if len(q) else np.nan,
                     n_psf=int((q.pri == 0).sum()), n_ap02=int((q.pri == 1).sum()), n_ap04=int((q.pri == 2).sum()), n_exp=len(ep), n_exp_rejected=int(ep.bad.sum()),
                     shift_range_pix=float(max(np.ptp(inf.sx), np.ptp(inf.sy))), mag_p05=float(q.mag.quantile(0.05)) if len(q) else np.nan,
                     mag_p50=float(q.mag.median()) if len(q) else np.nan, mag_p95=float(q.mag.quantile(0.95)) if len(q) else np.nan,
                     sat_flag_mag=float(q[q.sat_frac > 0.5].mag.quantile(0.9)) if (q.sat_frac > 0.5).sum() > 5 else np.nan))
sets = pd.DataFrame(rows); sets.to_csv(os.path.join(RES, "datamap_sets.csv"), index=False)
say("\nPer detector and date (r = distance of the quality stars from the cluster centre):"); say(sets.round(2).to_string())
say("\ntotals per date:"); say(sets.groupby("date")[["n_ref", "n_quality", "n_psf", "n_ap02", "n_ap04"]].sum().to_string())
st = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(os.path.join(SEARCH, "*_stars.parquet")))], ignore_index=True)
st = st[st.qual]
st["r"] = np.hypot((st.ra - M13_RA) * np.cos(np.radians(M13_DEC)), st.dec - M13_DEC) * 60
pr = []
for d in (0, 1):
    for zone, lo, hi in (("r<1.5'", 0, 1.5), ("1.5-4'", 1.5, 4), ("4-10'", 4, 10), (">10'", 10, 99)):
        g = st[(st.date == d) & (st.r >= lo) & (st.r < hi)]
        for m0 in np.arange(14, 25.5, 0.5):
            b = g[(g.mag >= m0) & (g.mag < m0 + 0.5)]
            if len(b) < 15: continue
            pr.append(dict(date=d, zone=zone, mag_lo=m0, n=len(b), sig_eff_med_pct=100 * b.sig_eff.median(), sig_eff_p16_pct=100 * b.sig_eff.quantile(0.16),
                           sig_eff_p84_pct=100 * b.sig_eff.quantile(0.84), frac_psf=float((b.pri == 0).mean()), frac_sat_flag=float((b.sat_frac > 0.5).mean()),
                           beta12_med=float(b.beta12.median())))
pr = pd.DataFrame(pr); pr.to_csv(os.path.join(RES, "precision_vs_mag.csv"), index=False)
say("\nPer-exposure photometric precision (robust scatter of the detrended primary light curve, % of the star's flux):")
say(pr.pivot_table(index="mag_lo", columns=["date", "zone"], values="sig_eff_med_pct").round(2).to_string())
say("\nnumber of quality stars:"); say(pr.pivot_table(index="mag_lo", columns=["date", "zone"], values="n").fillna(0).astype(int).to_string())
say("\nfraction of stars carrying the SATURATED flag in >50% of exposures:"); say(pr.pivot_table(index="mag_lo", columns=["date"], values="frac_sat_flag", aggfunc="mean").round(2).to_string())
try:
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    ramp = {"r<1.5'": "#0f3a70", "1.5-4'": "#257de0", "4-10'": "#6aa9ec", ">10'": "#b9d7f8"}
    for ax, d in zip(axs, (0, 1)):
        for zone, c in ramp.items():
            b = pr[(pr.date == d) & (pr.zone == zone)]
            ax.plot(b.mag_lo + 0.25, b.sig_eff_med_pct, "o-", ms=3, lw=1.3, color=c, label=f"{zone} from centre")
        ax.set_yscale("log"); ax.set_xlabel("F146 AB magnitude"); ax.grid(alpha=0.3)
        ax.set_title("date 0: 2026-10-02 (dithered, WFI02 on cluster)" if d == 0 else "date 1: 2026-11-04/05 (staring, WFI14 on cluster)", fontsize=10)
    axs[0].set_ylabel("scatter per 66 s exposure (% of star flux)"); axs[0].legend(fontsize=8)
    fig.tight_layout(); fig.savefig(os.path.join(RES, "precision.png"), dpi=110)
except Exception as ex:
    say("figure failed", repr(ex))
out.close()
