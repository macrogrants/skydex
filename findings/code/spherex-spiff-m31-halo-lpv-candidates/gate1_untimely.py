"""Gate 1 with unTimely (Meisner et al. 2023; unWISE time-resolved coadd catalogues, neo7, 2010-2020).

For each object in results/untimely_objects.csv (cut files from untimely_fetch.py):
  1. match every primary source within 25' across epochs;
  2. ensemble zero point per epoch from bright, clean, always-detected stars (absorbs epoch-wide
     offsets, including scan-direction ones, since each epoch has one scan direction);
  3. variability statistics (reduced chi2 vs constant, fractional rms, p90/p10 flux ratio);
  4. percentile of the object among isolated field sources within 0.35 mag (empirical control:
     same field, same pipeline, same brightness);
  5. Lomb-Scargle period search 100-2500 d with bootstrap false-alarm probability.

Outputs: results/untimely_summary.csv, results/untimely_lc_<name>_<band>.csv,
         results/untimely_periods.csv, results/untimely_lightcurves_<group>.png
"""
import glob, sys
from pathlib import Path
import numpy as np, pandas as pd
from astropy.coordinates import SkyCoord
import astropy.units as u
from astropy.timeseries import LombScargle
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
CUT = ROOT / "cache" / "untimely_cut"; RES = ROOT / "results"
MATCH = 1.5 * u.arcsec
TGT_MATCH = 2.5   # arcsec, per-epoch target match
OBJ = pd.read_csv(RES / "untimely_objects.csv")

def load(name, band):
    eps = [pd.read_csv(f) for f in sorted(glob.glob(str(CUT / f"{name}_{band}_e*.csv.gz")))]
    return [e for e in eps if len(e)]

def matrix(eps, ref_ra, ref_dec):
    ref = SkyCoord(ref_ra * u.deg, ref_dec * u.deg)
    shape = (len(ref_ra), len(eps))
    F = np.full(shape, np.nan); E = F.copy(); Q = F.copy(); FF = F.copy()
    meta = []
    for j, e in enumerate(eps):
        idx, sep, _ = ref.match_to_catalog_sky(SkyCoord(e.ra.values * u.deg, e.dec.values * u.deg))
        ok = sep < MATCH
        F[ok, j] = e.flux.values[idx[ok]]; E[ok, j] = e.dflux.values[idx[ok]]
        Q[ok, j] = e.qf.values[idx[ok]]; FF[ok, j] = e.fracflux.values[idx[ok]]
        meta.append(dict(epoch=int(e.EPOCH.iloc[0]), forward=int(e.FORWARD.iloc[0]), mjd=float(e.MJDMEAN.median())))
    return F, E, Q, FF, pd.DataFrame(meta)

def stats(f, e):
    ok = np.isfinite(f) & np.isfinite(e) & (e > 0)
    f, e = f[ok], e[ok]
    if len(f) < 8:
        return dict(n=len(f), chi2r=np.nan, rms_frac=np.nan, ratio=np.nan, med=np.nanmedian(f) if len(f) else np.nan)
    w = 1 / e ** 2; m = np.sum(w * f) / np.sum(w)
    lo, hi = np.percentile(f, [10, 90])
    return dict(n=len(f), chi2r=np.sum(((f - m) / e) ** 2) / (len(f) - 1),
                rms_frac=np.std(f, ddof=1) / np.median(f), ratio=hi / lo if lo > 0 else np.nan, med=np.median(f))

def analyse(name, ra, dec, band):
    eps = load(name, band)
    ref = max(eps, key=len)
    c0 = SkyCoord(ra * u.deg, dec * u.deg)
    rlist = ref[["ra", "dec"]].reset_index(drop=True)
    tsep = c0.separation(SkyCoord(rlist.ra.values * u.deg, rlist.dec.values * u.deg))
    if tsep.min() > MATCH:     # target missing from reference epoch: add it
        rlist = pd.concat([pd.DataFrame(dict(ra=[ra], dec=[dec])), rlist]).reset_index(drop=True)
        tsep = c0.separation(SkyCoord(rlist.ra.values * u.deg, rlist.dec.values * u.deg))
    ti = int(np.argmin(tsep))
    F, E, Q, FF, meta = matrix(eps, rlist.ra.values, rlist.dec.values)
    med = np.nanmedian(F, axis=1)
    clean = (np.isfinite(F).sum(1) == F.shape[1]) & (np.nanmin(Q, 1) > 0.9) & (np.nanmin(FF, 1) > 0.9)
    bright = clean & (med > np.nanpercentile(med[clean], 70)); bright[ti] = False
    zp = np.nanmedian(F[bright] / med[bright, None], axis=0)
    Fc, Ec = F / zp, E / zp
    # Target re-measured per epoch: nearest primary source within TGT_MATCH of the input position
    # (follows proper motion and centroid jitter, which a fixed 1.5" reference match does not).
    offs, nbr = [], []
    for j, e in enumerate(eps):
        ce = SkyCoord(e.ra.values * u.deg, e.dec.values * u.deg)
        d = c0.separation(ce).arcsec
        k = int(np.argmin(d))
        if d[k] < TGT_MATCH:
            Fc[ti, j] = e.flux.values[k] / zp[j]; Ec[ti, j] = e.dflux.values[k] / zp[j]
            offs.append(d[k]); nbr.append(np.sort(ce[k].separation(ce).arcsec)[1])
        else:
            Fc[ti, j] = Ec[ti, j] = np.nan
    st = pd.DataFrame([stats(Fc[i], Ec[i]) for i in range(len(rlist))])
    st["mag"] = 22.5 - 2.5 * np.log10(st.med.clip(lower=1e-3))
    cc = SkyCoord(rlist.ra.values * u.deg, rlist.dec.values * u.deg)
    _, d2, _ = cc.match_to_catalog_sky(cc, nthneighbor=2)
    st["nn_arcsec"] = d2.arcsec
    st.loc[ti, "nn_arcsec"] = float(np.min(nbr)) if nbr else np.nan   # closest neighbour in any epoch
    tgt = st.iloc[ti]
    ctrl = st[(np.abs(st.mag - tgt.mag) < 0.35) & (st.n >= 0.8 * F.shape[1]) & (st.index != ti) & (st.nn_arcsec > 8)]
    pct = {k: float((ctrl[k] < tgt[k]).mean() * 100) if len(ctrl) else np.nan for k in ("chi2r", "rms_frac", "ratio")}
    lc = meta.copy(); lc["flux"] = Fc[ti]; lc["dflux"] = Ec[ti]; lc["zp"] = zp
    lc["mag"] = 22.5 - 2.5 * np.log10(np.clip(lc.flux, 1e-3, None)); lc["magerr"] = 1.0857 * lc.dflux / lc.flux
    lc.to_csv(RES / f"untimely_lc_{name}_{band}.csv", index=False)
    return lc, dict(object=name, band=band, target_sep_arcsec=float(np.median(offs)) if offs else np.nan, target_sep_max_arcsec=float(np.max(offs)) if offs else np.nan, target_nn_arcsec=float(tgt.nn_arcsec),
                    n_epochs=int(tgt.n), n_epochs_total=F.shape[1], mag=float(tgt.mag), chi2r=float(tgt.chi2r),
                    rms_frac=float(tgt.rms_frac), p90_p10_ratio=float(tgt.ratio), n_control=len(ctrl),
                    ctrl_rms_frac_median=float(ctrl.rms_frac.median()) if len(ctrl) else np.nan,
                    ctrl_rms_frac_p99=float(ctrl.rms_frac.quantile(0.99)) if len(ctrl) else np.nan,
                    pct_chi2r=pct["chi2r"], pct_rms=pct["rms_frac"], pct_ratio=pct["ratio"],
                    n_ensemble_stars=int(bright.sum()))

def periods(lc):
    lc = lc.dropna(subset=["flux", "dflux"]); lc = lc[lc.dflux > 0]
    if len(lc) < 10: return dict(best_period_d=np.nan, power=np.nan, fap_bootstrap=np.nan, next_peaks_d="")
    freq = np.linspace(1 / 2500, 1 / 100, 30000)
    ls = LombScargle(lc.mjd, lc.flux, lc.dflux); p = ls.power(freq); i = int(np.argmax(p))
    fap = ls.false_alarm_probability(p[i], minimum_frequency=freq[0], maximum_frequency=freq[-1],
                                     method="bootstrap", method_kwds=dict(n_bootstraps=1000, random_seed=1))
    top = []
    for k in np.argsort(p)[::-1]:
        P = 1 / freq[k]
        if all(abs(P - q) / q > 0.05 for q in top): top.append(P)
        if len(top) == 4: break
    return dict(best_period_d=1 / freq[i], power=float(p[i]), fap_bootstrap=float(fap),
                next_peaks_d=", ".join(f"{q:.0f}" for q in top[1:]))

if __name__ == "__main__":
    only = set(sys.argv[1:])
    rows, curves = [], {}
    for _, o in OBJ.iterrows():
        if only and o["name"] not in only: continue
        if len(glob.glob(str(CUT / f"{o['name']}_w1_e*.csv.gz"))) < 10:
            print(o["name"], "no cut data"); continue
        for band in ("w1", "w2"):
            try:
                lc, s = analyse(o["name"], o.ra, o.dec, band)
            except Exception as e:
                print(o["name"], band, "FAILED", repr(e)[:200]); continue
            s.update(periods(lc)); s.update(group=o.group, spiff_autotype=o.spiff_autotype, pm=o.pm, d_M31=o.d_M31,
                                            spherex_z=o.z_all)
            rows.append(s); curves[(o["name"], band)] = lc
            print(f"{o['name']:9s} {band} {o.group:14s} mag={s['mag']:.2f} rms={s['rms_frac']:.3f} "
                  f"pct_rms={s['pct_rms']:.1f} chi2r={s['chi2r']:.1f} P={s['best_period_d']:.0f} fap={s['fap_bootstrap']:.3f}", flush=True)
    S = pd.DataFrame(rows); S.to_csv(RES / "untimely_summary.csv", index=False)
    # one figure per group
    for g, sub in S[S.band == "w1"].groupby("group"):
        names = list(sub.object)
        fig, axes = plt.subplots(len(names), 1, figsize=(8, 1.9 * len(names)), sharex=True, squeeze=False)
        for ax, n in zip(axes[:, 0], names):
            for band, col in (("w1", "C0"), ("w2", "C3")):
                if (n, band) not in curves: continue
                lc = curves[(n, band)]; ok = lc.flux > 0
                ax.errorbar(lc.mjd[ok], lc.mag[ok], lc.magerr[ok], fmt="o", ms=3, color=col)
            r = sub[sub.object == n].iloc[0]
            ax.invert_yaxis(); ax.set_ylabel("mag", fontsize=7)
            ax.set_title(f"{n} ({r.spiff_autotype}, pm {r.pm:.0f} mas/yr): W1 rms {r.rms_frac:.0%}, field pct {r.pct_rms:.1f}", fontsize=7)
        axes[-1, 0].set_xlabel("MJD"); fig.tight_layout(); fig.savefig(RES / f"untimely_lightcurves_{g}.png", dpi=110)
