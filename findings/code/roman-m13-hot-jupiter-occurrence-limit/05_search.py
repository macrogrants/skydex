#!/usr/bin/env python
"""Transit search of one light-curve set (dataset, detector, date): detrending, single-event box search,
periodic box search (BLS), controls (inverted = brightenings from the same statistic; scrambled = one fixed
permutation of the exposure order per set) and injections through the whole per-star pipeline.

  05_search.py <ds> <det> <date> [--inj N] [--rows all|targets] [--force]

Outputs in work/exoplanet/search/<ds>/:
  <det>_d<date>_real.parquet   one row per searched star: single-event and BLS statistics for dips and for
                               brightenings, on the real and on the scrambled series, with shape metrics
  <det>_d<date>_inj.parquet    N rounds of one injected transit per star: truth and recovered statistics
  <det>_d<date>_sys.npz        per-exposure systematics: common-mode grids, PCA basis, s_exp, bad exposures
  <det>_d<date>_z.npy / _zmeta.parquet   detrended primary-flux residuals (float16, in sigma) of searched stars
"""
import os, sys, time, argparse, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from tlib import *

NPCA = 6
MAG_RANGE = {"m13": (15.5, 24.5), "lmc": (18.0, 23.5), "s1092": (16.0, 23.5)}
HP_WIN_H = 5.0          # high-pass (running median) window before BLS
BLS_PMIN_H = 2.4
S_METRIC = 5.0          # events above this S get shape metrics


def highpass(z, t, win_h=HP_WIN_H, bin_h=0.3):
    """Subtract a running median (window win_h) computed on bin_h-binned medians and interpolated back."""
    nb = max(3, int(np.ceil((t[-1] - t[0]) / bin_h)))
    edges = np.linspace(t[0], t[-1] + 1e-6, nb + 1)
    kb = np.clip(np.searchsorted(edges, t, side="right") - 1, 0, nb - 1)
    out = np.empty_like(z)
    half = max(1, int(round(win_h / bin_h / 2)))
    tc = 0.5 * (edges[:-1] + edges[1:])
    for s in range(0, len(z), 20000):
        zz = z[s:s + 20000]
        B = np.full((len(zz), nb), np.nan, "f4")
        for b in range(nb):
            m = kb == b
            if m.any(): B[:, b] = np.nanmedian(zz[:, m], axis=1)
        R = np.empty_like(B)
        for b in range(nb):
            R[:, b] = np.nanmedian(B[:, max(0, b - half):b + half + 1], axis=1)
        R = np.nan_to_num(R)
        # linear interpolation back to exposure times
        i = np.clip(np.searchsorted(tc, t) - 1, 0, nb - 2)
        w = np.clip((t - tc[i]) / (tc[i + 1] - tc[i]), 0, 1)
        out[s:s + 20000] = zz - (R[:, i] * (1 - w) + R[:, i + 1] * w)
    return out


def per_star(Fd, rows, ref, inf, sysd, decor, prim=None, alt=None):
    """Detrend the given rows in every flux type with the fixed ensemble products in sysd; pick (or apply)
    the primary and alternate flux per star.  Returns z_prim, z_alt, sigma_prim, sigma_alt, prim, alt, med."""
    refr = ref.iloc[rows].reset_index(drop=True)
    zs, sig, meds, nval = {}, {}, {}, {}
    for fx, F in Fd.items():
        r, med = residuals(F, sysd[fx]["E"], ref, rows)
        fin = finish(r, refr, inf, decor, s_exp=sysd[fx]["s_exp"], bad_exp=sysd[fx]["bad_exp"], B=sysd[fx]["B"])
        zs[fx] = fin["z"]; sig[fx] = fin["sigma"]; meds[fx] = med; nval[fx] = np.isfinite(fin["z"]).mean(1)
    names = list(Fd)
    SG = np.stack([np.where(nval[f] >= 0.85, sig[f], np.inf) for f in names], axis=1)
    SG = np.where(np.isfinite(SG), SG, np.inf)
    if prim is None:
        order = np.argsort(SG, axis=1)
        prim = order[:, 0]; alt = order[:, 1]
    n = len(rows); ar = np.arange(n)
    zp = np.empty_like(zs[names[0]]); za = np.empty_like(zp)
    for i, f in enumerate(names):
        m = prim == i; zp[m] = zs[f][m]
        m = alt == i; za[m] = zs[f][m]
    sgm = np.stack([sig[f] for f in names], axis=1)
    medm = np.stack([meds[f] for f in names], axis=1)
    return zp, za, sgm[ar, prim], sgm[ar, alt], prim, alt, medm[ar, names.index("psf")] if "psf" in names else medm[ar, 0], SG


def run_searches(zp, za, t, sp, sa, dxy=None, do_bls=True, tag=""):
    """Single-event and BLS searches on z (already isolated-point clipped).  Returns a dict of columns."""
    out = {}
    res = single_search(zp, t, step=(2 if np.median(np.diff(t)) * 3600 < 150 else 1))
    for name in ("dip", "pos", "dip2"):
        for k in ("S", "Sw", "D", "t0", "dip", "nin", "rn") + (("oppfar",) if name != "dip2" else ()):
            out[f"se_{name}_{k}"] = res[name][k]
    for name, sgn in (("dip", 1.0), ("pos", -1.0)):
        S = res[name]["S"]
        sel = np.flatnonzero(S >= S_METRIC)
        cols = {k: np.full(len(zp), np.nan, "f4") for k in ("frac_low", "S_drop2", "vshape", "chi2_in", "slope", "oot_mad",
                                                             "S_alt", "dip_alt", "S_dx", "S_dy")}
        if len(sel):
            em = event_metrics(sgn * zp[sel], t, res[name]["t0"][sel], res[name]["D"][sel])
            for k in ("frac_low", "S_drop2", "vshape", "chi2_in", "slope", "oot_mad"):
                cols[k][sel] = em[k]
            Sa, da = box_stat(sgn * za[sel], t, res[name]["t0"][sel], res[name]["D"][sel])
            cols["S_alt"][sel] = Sa; cols["dip_alt"][sel] = da * sa[sel]           # fractional depth in the alternate flux
            if dxy is not None:
                for ax, A in zip(("S_dx", "S_dy"), dxy):
                    Sx, _ = box_stat(A[sel], t, res[name]["t0"][sel], res[name]["D"][sel])
                    cols[ax][sel] = Sx
        for k, v in cols.items(): out[f"se_{name}_{k}"] = v
    if do_bls:
        T = t[-1] - t[0]
        periods = period_grid(T, pmin_h=BLS_PMIN_H)
        zh = highpass(zp, t)
        b = bls(zh, t, periods)
        for name, sgn in (("dip", 1.0), ("pos", -1.0)):
            for k in ("S", "P", "t0", "D", "dip", "nin", "ntr", "SDE"):
                out[f"bls_{name}_{k}"] = b[name][k]
            fs = fold_stats(sgn * zh, t, b[name]["P"], b[name]["t0"], b[name]["D"])
            for k in ("oddeven", "S_sec", "dip_even", "dip_odd", "dip_sec", "ntr_cov", "ntr_sig", "dom"):
                out[f"bls_{name}_{k}"] = fs[k].astype("f4")
            fa = fold_stats(sgn * highpass(za, t), t, b[name]["P"], b[name]["t0"], b[name]["D"])
            n_in = np.maximum(b[name]["nin"], 1); n_out = np.maximum(np.isfinite(za).sum(1) - n_in, 1)
            out[f"bls_{name}_S_alt"] = (fa["dip_all"] / np.sqrt(1.0 / n_in + 1.0 / n_out)).astype("f4")
            out[f"bls_{name}_dip_alt"] = (fa["dip_all"] * sa).astype("f4")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ds"); ap.add_argument("det"); ap.add_argument("date", type=int)
    ap.add_argument("--inj", type=int, default=2)
    ap.add_argument("--rows", default="all")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--maxrows", type=int, default=0)
    ap.add_argument("--injrows", type=int, default=12000)
    a = ap.parse_args()
    ds, det, date = a.ds, a.det, a.date
    odir = os.path.join(WORK, "search", ds); os.makedirs(odir, exist_ok=True)
    tag = os.path.join(odir, f"{det}_d{date}")
    if os.path.exists(tag + ".done") and not a.force:
        print(tag, "done already"); return
    T0 = time.time()
    cfg = DATASETS[ds]; decor = cfg["decor"][date]
    S = load_set(ds, det, date)
    ref, inf, t = S["ref"], S["inf"], S["t"]
    n, ne = len(ref), len(t)
    tg = pd.read_parquet(os.path.join(WORK, "targets", f"{ds}.parquet"))
    tg = tg[(tg.det == det) & (tg.date == date)].set_index("sid").reindex(ref.sid.values)
    mag0 = ab_mag(ref.psf_flux.values)
    edge = (ref.x_psf.values < 20) | (ref.x_psf.values > 4068) | (ref.y_psf.values < 20) | (ref.y_psf.values > 4068)
    sel = (mag0 >= MAG_RANGE[ds][0]) & (mag0 <= MAG_RANGE[ds][1]) & ~edge
    if a.rows == "targets":
        sel &= tg["search"].fillna(False).values.astype(bool)
    rows = np.flatnonzero(sel)
    if a.maxrows and len(rows) > a.maxrows:
        rows = np.sort(np.random.default_rng(5).choice(rows, a.maxrows, replace=False))
    print(f"{ds} {det} d{date}: {n} stars, {ne} exposures, T = {t[-1]:.2f} h, searching {len(rows)} rows", flush=True)
    # ---- ensemble products per flux type (from all stars), then per-star detrending of the searched rows
    sysd, Fd = {}, {}
    for fx in cfg["fluxes"]:
        F = valid_flux(S, fx)
        E = ensemble(F, ref)
        sub = E["sub"]
        if len(sub) > 8000: sub = np.sort(np.random.default_rng(7).choice(sub, 8000, replace=False))
        rsub, _ = residuals(F[sub], E, ref, sub)
        refs = ref.iloc[sub].reset_index(drop=True)
        f0 = finish(rsub, refs, inf, decor, good=None, cm_med=E["cm_med"])
        B, ev = pca_basis(f0["r"], np.ones(len(sub), bool), k=NPCA)
        f1 = finish(rsub, refs, inf, decor, good=None, cm_med=E["cm_med"], B=B)
        sysd[fx] = dict(E=E, B=B, s_exp=f1["s_exp"], bad_exp=f1["bad_exp"], ev=ev)
        Fd[fx] = F[rows]
        del F
        print(f"  {fx}: common mode rms {100 * np.std(E['cm_med']):.3f}%, bad exposures {int(f1['bad_exp'].sum())}, PCA variance fractions {np.round(ev[:NPCA], 3)}  [{time.time() - T0:.0f}s]", flush=True)
    np.savez_compressed(tag + "_sys.npz", t=t, mjd=S["mjd"], sx=inf.sx.values, sy=inf.sy.values,
                        **{f"{fx}_{k}": (sysd[fx]["E"][k] if k in ("C", "magc", "cm_med") else sysd[fx][k])
                           for fx in sysd for k in ("C", "magc", "cm_med", "B", "s_exp", "bad_exp", "ev")})
    zp, za, sp, sa, prim, alt, med, SG = per_star(Fd, rows, ref, inf, sysd, decor)
    zp, nspk = clip_isolated(zp); za, _ = clip_isolated(za)
    # centroid residual series (measured minus predicted position), normalised per star, for the blend test
    dxy = []
    for k in ("dx", "dy"):
        A = np.array(S[k][rows], dtype="f4")
        A -= np.nanmedian(A, axis=1, keepdims=True)
        with np.errstate(all="ignore"):
            A /= np.where(_mad(A, axis=1, keepdims=True) > 0, _mad(A, axis=1, keepdims=True), np.nan)
        dxy.append(A)
    names = list(cfg["fluxes"])
    base = dict(ds=ds, det=det, date=date, sid=ref.sid.values[rows], ra=ref.ra.values[rows], dec=ref.dec.values[rows],
                x=ref.x_psf.values[rows], y=ref.y_psf.values[rows], mag=ab_mag(med), sigma=sp, sigma_alt=sa,
                prim=np.array(names)[prim], alt=np.array(names)[alt], nvalid=np.isfinite(zp).sum(1), nspike=nspk,
                nn_distance=ref.nn_distance.values[rows], is_extended=ref.is_extended.values[rows].astype(bool))
    print(f"  detrended [{time.time() - T0:.0f}s]", flush=True)
    real = run_searches(zp, za, t, sp, sa, dxy)
    print(f"  real searches done [{time.time() - T0:.0f}s]", flush=True)
    perm = np.random.default_rng(1000 + date * 100 + int(det[3:])).permutation(ne)
    scr = run_searches(zp[:, perm], za[:, perm], t, sp, sa, [d[:, perm] for d in dxy])
    print(f"  scrambled searches done [{time.time() - T0:.0f}s]", flush=True)
    df = pd.DataFrame(base)
    for k, v in real.items(): df[k] = v
    for k, v in scr.items(): df["scr_" + k] = v
    df.to_parquet(tag + "_real.parquet")
    np.save(tag + "_z.npy", np.clip(np.nan_to_num(zp, nan=-99.0), -99, 99).astype("f2"))
    pd.DataFrame(dict(sid=ref.sid.values[rows], sigma=sp)).to_parquet(tag + "_zmeta.parquet")
    del zp, za, real, scr
    # ---- injections: one transit per star and round, into the raw fluxes of all flux types
    if a.inj > 0:
        rng = np.random.default_rng(2000 + date * 100 + int(det[3:]))
        Tspan = t[-1] - t[0]
        rho_t = tg["rho_sun"].values[rows] if "rho_sun" in tg else np.full(len(rows), np.nan)
        parts = []
        for rnd in range(a.inj):
            isub = np.arange(len(rows)) if len(rows) <= a.injrows else np.sort(rng.choice(len(rows), a.injrows, replace=False))
            m = len(isub)
            P = np.exp(rng.uniform(np.log(0.12), np.log(12.0), m))                       # days
            depth = np.exp(rng.uniform(np.log(0.001), np.log(0.12), m)); k = np.sqrt(depth)
            shape_ld = rng.random(m) < 0.5
            b = np.where(shape_ld, rng.uniform(0, 0.9, m), 0.0)
            rt = rho_t[isub]
            rho = np.where(np.isfinite(rt) & (rt > 0.05) & (rt < 60), rt, np.exp(rng.uniform(np.log(0.5), np.log(10), m)))
            rho = rho * np.exp(rng.normal(0, 0.3, m))
            t0 = rng.uniform(0, np.minimum(P * 24.0, Tspan), m)                          # a mid-transit inside the series
            model = np.zeros((m, ne), "f4")
            for s in range(0, m, 5000):
                sl = slice(s, s + 5000)
                mb = transit_lc(t, P[sl], t0[sl], k[sl], rho[sl], b[sl], "box")
                ml = transit_lc(t, P[sl], t0[sl], k[sl], rho[sl], b[sl], "ld")
                model[sl] = np.where(shape_ld[sl, None], ml, mb)
            dur = transit_duration_h(P, rho, k, b)
            Fi = {fx: Fd[fx][isub] * (1.0 - model) for fx in Fd}
            zpi, zai, spi, sai, _, _, _, _ = per_star(Fi, rows[isub], ref, inf, sysd, decor, prim=prim[isub], alt=alt[isub])
            zpi, _ = clip_isolated(zpi); zai, _ = clip_isolated(zai)
            rec = run_searches(zpi, zai, t, spi, sai, [d_[isub] for d_ in dxy])
            d = pd.DataFrame(dict(ds=ds, det=det, date=date, sid=ref.sid.values[rows[isub]], round=rnd, mag=base["mag"][isub], sigma0=sp[isub],
                                  inj_P=P, inj_depth=depth, inj_k=k, inj_b=b, inj_rho=rho, inj_t0=t0, inj_dur=dur, inj_ld=shape_ld,
                                  inj_ntr=np.floor((Tspan - t0) / (P * 24.0)).astype(int) + 1, sigma=spi))
            for kk, v in rec.items():
                if kk.startswith("se_dip_") or kk.startswith("bls_dip_") or kk in ("se_pos_S", "bls_pos_S", "se_dip2_S", "se_dip2_t0"):
                    d[kk] = v
            parts.append(d)
            print(f"  injection round {rnd} done [{time.time() - T0:.0f}s]", flush=True)
        pd.concat(parts, ignore_index=True).to_parquet(tag + "_inj.parquet")
    json.dump(dict(n=int(n), nrows=int(len(rows)), ne=int(ne), T_h=float(t[-1]), seconds=time.time() - T0), open(tag + ".done", "w"))
    print(f"{tag} finished in {time.time() - T0:.0f}s", flush=True)


if __name__ == "__main__":
    from tlib import _mad
    main()
