#!/usr/bin/env python
"""Characterise survivors: re-detrend the star in all three flux types with the stored ensemble products,
fit a trapezoid to the event, measure the depth per flux type, the centroid and background during the event,
derive the companion radius and the duration checks, and look for the same star on the other date.

  11_characterise.py <ds> <survivors.csv> [--kind se|bls] [--max N]
Outputs: work/exoplanet/cand/<ds>_<kind>_characterised.csv, one PNG and one light-curve CSV per survivor.
"""
import os, sys, json, argparse
import numpy as np, pandas as pd
from scipy.optimize import least_squares
sys.path.insert(0, os.path.dirname(__file__))
from tlib import *
from tlib import _mad
import importlib
tg4 = importlib.import_module("04_targets")
CAND = os.path.join(WORK, "cand")


def trapezoid(t, t0, depth, T14, frac):
    """Symmetric trapezoid: total duration T14, ingress = egress = frac * T14 (0 < frac <= 0.5)."""
    x = np.abs(t - t0); T12 = frac * T14
    flat = T14 / 2 - T12
    return -depth * np.clip((T14 / 2 - x) / max(T12, 1e-6), 0, 1)


def fit_trap(t, r, s, t0, D, depth, period=0.0, frac_fixed=None):
    dt = t - t0
    if period > 0: dt = np.mod(dt + period / 2, period) - period / 2
    w = np.isfinite(r) & (np.abs(dt) < D / 2 + 2.0)
    tt, rr = dt[w], r[w]
    def res(p):
        frac = frac_fixed if frac_fixed is not None else p[4]
        m = trapezoid(tt, p[0], p[1], p[2], frac) + p[3]
        return (rr - m) / s
    p0 = [0.0, max(depth, 1e-4), D, 0.0] + ([] if frac_fixed is not None else [0.15])
    lo = [-D, 0, 0.2, -1] + ([] if frac_fixed is not None else [0.01]); hi = [D, 1, 8, 1] + ([] if frac_fixed is not None else [0.5])
    best = None
    for T0 in (D, 0.7 * D, 1.3 * D):
        p = list(p0); p[2] = T0
        try:
            f = least_squares(res, p, bounds=(lo, hi))
        except Exception:
            continue
        if best is None or f.cost < best.cost: best = f
    if best is None: return None
    chi2 = 2 * best.cost; n = len(rr)
    try:
        cov = np.linalg.inv(best.jac.T @ best.jac) * max(1.0, chi2 / max(n - len(best.x), 1))
        err = np.sqrt(np.diag(cov))
    except Exception:
        err = np.full(len(best.x), np.nan)
    return dict(p=best.x, err=err, chi2=chi2, n=n)


def detrend_star(ds, det, date, sids):
    """Detrended residuals r (fractions) of the given stars in every flux type, using the stored ensemble products."""
    S = load_set(ds, det, date)
    ref, inf, t = S["ref"], S["inf"], S["t"]
    Z = np.load(os.path.join(WORK, "search", ds, f"{det}_d{date}_sys.npz"))
    rows = np.array([int(np.flatnonzero(ref.sid.values == s)[0]) for s in sids])
    order = np.argsort(rows); rows_s = rows[order]
    out = {}
    refr = ref.iloc[rows_s].reset_index(drop=True)
    for fx in DATASETS[ds]["fluxes"]:
        F = valid_flux(S, fx, rows_s)
        E = dict(C=Z[f"{fx}_C"], magc=Z[f"{fx}_magc"])
        r, med = residuals(F, E, ref, rows_s)
        fin = finish(r, refr, inf, DATASETS[ds]["decor"][date], s_exp=Z[f"{fx}_s_exp"], bad_exp=Z[f"{fx}_bad_exp"], B=Z[f"{fx}_B"])
        inv = np.argsort(order)
        out[fx] = dict(r=fin["r"][inv], sigma=fin["sigma"][inv], med=med[inv])
    aux = {k: np.array(S[k][rows_s], "f4")[np.argsort(order)] for k in ("dx", "dy")}
    bk = os.path.join(DATASETS[ds]["lcdir"], f"{det}_d{date}_bkg.npy")
    if os.path.exists(bk): aux["bkg"] = np.array(np.load(bk, mmap_mode="r")[rows_s], "f4")[np.argsort(order)]
    return t, S["mjd"], out, aux, ref.iloc[rows].reset_index(drop=True)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("ds"); ap.add_argument("csv"); ap.add_argument("--kind", default="se"); ap.add_argument("--max", type=int, default=60)
    ap.add_argument("--tag", default="")
    a = ap.parse_args(); ds = a.ds
    os.makedirs(CAND, exist_ok=True)
    sv = pd.read_csv(a.csv).head(a.max)
    pre = "se_dip_" if a.kind == "se" else "bls_dip_"
    tgt = pd.read_parquet(os.path.join(WORK, "targets", f"{ds}.parquet"))
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    rows = []
    for (det, date), g in sv.groupby(["det", "date"]):
        t, mjd, FX, aux, refr = detrend_star(ds, det, date, g.sid.values)
        for q, (_, c) in enumerate(g.iterrows()):
            prim = c.prim; t0 = c[pre + "t0"]; D = c[pre + "D"]; P = c["bls_dip_P"] if a.kind == "bls" else 0.0
            r = FX[prim]["r"][q]; s = FX[prim]["sigma"][q]
            f = fit_trap(t, r, s, t0, D, c.depth, P)
            fv = fit_trap(t, r, s, t0, D, c.depth, P, frac_fixed=0.5)
            fb = fit_trap(t, r, s, t0, D, c.depth, P, frac_fixed=0.02)
            rec = dict(ds=ds, det=det, date=int(date), sid=int(c.sid), ra=c.ra, dec=c.dec, mag=c.mag, pop=c.get("pop"), tpop=c.get("tpop"), prim=prim,
                       S=c[pre + "S"], rstar=c.get("rstar"), rstar_ferr=c.get("rstar_ferr"), rho_sun=c.get("rho_sun"), r_method=c.get("r_method"))
            if f is not None:
                t0f = t0 + f["p"][0]; dep, T14, frac = f["p"][1], f["p"][2], f["p"][4]
                rec.update(t0_h=t0f, t0_mjd=float(np.interp(t0f, t, mjd)) if P == 0 else float(mjd.min() + t0f / 24.0), t0_err_h=f["err"][0], depth=dep, depth_err=f["err"][1], T14_h=T14, T14_err_h=f["err"][2],
                           ingress_frac=frac, ingress_frac_err=f["err"][4], chi2_trap=f["chi2"], chi2_V=fv["chi2"] if fv else np.nan,
                           chi2_box=fb["chi2"] if fb else np.nan, n_fit=f["n"], period_h=P)
                # depth per flux type at the fitted shape (linear amplitude fit)
                dt = t - t0f
                if P > 0: dt = np.mod(dt + P / 2, P) - P / 2
                shape = -trapezoid(dt, 0.0, 1.0, T14, frac)
                win = np.abs(dt) < T14 / 2 + 2.0
                for fx in FX:
                    rr = FX[fx]["r"][q]; w = win & np.isfinite(rr)
                    if w.sum() < 10: continue
                    A = np.c_[shape[w], np.ones(w.sum())]
                    co, *_ = np.linalg.lstsq(A, -rr[w], rcond=None)
                    resid = -rr[w] - A @ co
                    ed = np.sqrt(np.sum(resid ** 2) / max(w.sum() - 2, 1) * np.linalg.inv(A.T @ A)[0, 0])
                    rec[f"depth_{fx}"] = co[0]; rec[f"depth_err_{fx}"] = ed
                # centroid and background during the event
                inb = np.abs(dt) < T14 / 2 * 0.8; oot = (np.abs(dt) > T14 / 2 + 0.1) & (np.abs(dt) < T14 / 2 + 2.0)
                for k, A in aux.items():
                    v = A[q]
                    if np.isfinite(v[inb]).sum() > 2 and np.isfinite(v[oot]).sum() > 5:
                        d_ = np.nanmean(v[inb]) - np.nanmean(v[oot]); e_ = np.nanstd(v[oot]) * np.sqrt(1 / np.isfinite(v[inb]).sum() + 1 / np.isfinite(v[oot]).sum())
                        rec[f"d{k}_in_out"] = d_; rec[f"d{k}_err"] = e_
                R = c.get("rstar"); fe = c.get("rstar_ferr")
                if R is not None and np.isfinite(R):
                    rc = R * np.sqrt(max(dep, 0)) * RSUN_RJ
                    rec["rcomp_rj"] = rc; rec["rcomp_rj_err"] = rc * np.hypot(fe, 0.5 * f["err"][1] / max(dep, 1e-6))
                    rho = c.get("rho_sun")
                    if rho is not None and np.isfinite(rho):
                        k_ = np.sqrt(max(dep, 0))
                        if P > 0:
                            rec["T14_central_h"] = float(transit_duration_h(P / 24.0, rho, k_, 0.0))
                        else:
                            rec["P_circ_d"] = float((T14 / (1.816 * (1 + k_))) ** 3 * rho)
            rows.append(rec)
            # light-curve table and figure
            lab = f"{ds}_{det}_d{date}_{int(c.sid)}{a.tag}"
            lc = pd.DataFrame(dict(t_h=t, mjd_mid=mjd, **{f"r_{fx}": FX[fx]["r"][q] for fx in FX}, **{k: aux[k][q] for k in aux}))
            lc["mjd_mid"] = lc.mjd_mid.map(lambda v: f"{v:.7f}")            # UTC mid-exposure, full precision
            lc.to_csv(os.path.join(CAND, lab + "_lc.csv"), index=False, float_format="%.6g")
            fig, ax = plt.subplots(1, 3, figsize=(17, 4.5))
            cols = dict(psf="C0", ap02="C1", ap04="C2")
            for fx in FX:
                ax[0].plot(t, 100 * FX[fx]["r"][q] + (0 if fx == prim else np.nan), ".", ms=2, color="0.6")
            nb = 8; tb = t[: len(t) // nb * nb].reshape(-1, nb).mean(1); rb = np.nanmean(r[: len(t) // nb * nb].reshape(-1, nb), axis=1)
            ax[0].plot(tb, 100 * rb, "k.-", lw=0.6, ms=4)
            ax[0].set_xlabel("hours since first exposure"); ax[0].set_ylabel(f"relative flux change (%), {prim}"); ax[0].set_title(f"{lab}  mag {c.mag:.2f}  S = {c[pre + 'S']:.1f}")
            if f is not None:
                dt = t - rec["t0_h"]
                if P > 0: dt = np.mod(dt + P / 2, P) - P / 2
                w = np.abs(dt) < rec["T14_h"] / 2 + 2.2
                for fx in FX:
                    ax[1].plot(dt[w], 100 * FX[fx]["r"][q][w], ".", ms=3, color=cols.get(fx, "k"), alpha=0.6, label=f"{fx}: {100 * rec.get('depth_' + fx, np.nan):.2f}%")
                xs = np.linspace(-rec["T14_h"] / 2 - 2.2, rec["T14_h"] / 2 + 2.2, 400)
                ax[1].plot(xs, 100 * (trapezoid(xs, 0, rec["depth"], rec["T14_h"], rec["ingress_frac"]) + f["p"][3]), "k-")
                ax[1].legend(fontsize=7); ax[1].set_xlabel("hours from mid-event"); ax[1].set_ylabel("relative flux change (%)")
                ax[1].set_title(f"depth {100 * rec['depth']:.2f}+-{100 * rec['depth_err']:.2f}%  T14 {rec['T14_h']:.2f} h  ingress/T14 {rec['ingress_frac']:.2f}", fontsize=9)
                for k, col in (("dx", "C0"), ("dy", "C1")):
                    ax[2].plot(dt[w], aux[k][q][w] - np.nanmedian(aux[k][q]), ".", ms=3, color=col, label=k + " (pixels)")
                ax[2].axvspan(-rec["T14_h"] / 2, rec["T14_h"] / 2, color="0.9"); ax[2].legend(fontsize=7); ax[2].set_xlabel("hours from mid-event")
                ax[2].set_title("catalogue centroid residual")
            plt.tight_layout(); plt.savefig(os.path.join(CAND, lab + ".png"), dpi=100); plt.close()
    R = pd.DataFrame(rows)
    out = os.path.join(CAND, f"{ds}_{a.kind}{a.tag}_characterised.csv")
    R.to_csv(out, index=False)
    pd.set_option("display.width", 300)
    show = [c for c in ("det", "date", "sid", "ra", "dec", "mag", "tpop", "S", "depth", "depth_err", "T14_h", "ingress_frac", "depth_psf", "depth_ap02", "depth_ap04",
                        "ddx_in_out", "ddx_err", "ddy_in_out", "ddy_err", "rstar", "rcomp_rj", "rcomp_rj_err", "P_circ_d", "period_h", "T14_central_h") if c in R]
    print(R[show].round(4).to_string())


if __name__ == "__main__":
    main()
