#!/usr/bin/env python
"""Joint analysis of a transit-like signal seen once on each of the two M13 dates (candidate M13 wfi12/1850 =
wfi15/6072): limb-darkened transit fit on a (k, b) grid, twin-binary alternative, period aliases allowed by the
two windows, duration against stellar density, limit on any second dip (secondary eclipse), sinusoidal
(ellipsoidal) amplitude limits.

  13_fit_candidate.py <lc_date0.csv> <lc_date1.csv> <t0_0_h> <t0_1_h> <flux column> <rstar> <rho_sun> <out prefix> <ra> <dec>
Outputs: <out>_fit.json, <out>_chi2grid.npz, <out>_aliases.csv, <out>_fit.png
"""
import os, sys, json
import numpy as np, pandas as pd
from scipy.optimize import least_squares
sys.path.insert(0, os.path.dirname(__file__))
from tlib import ld_transit, RSUN_RJ, _mad

U1, U2 = 0.30, 0.25


def model(dt, k, b, v, f=0.0, u=(U1, U2)):
    """Flux deficit (fraction of the total light) at times dt (h) from mid-event: disc of radius k crossing at
    impact parameter b with transverse speed v (stellar radii per hour); f = companion/primary flux ratio."""
    sep = np.sqrt(b * b + (v * dt) ** 2)
    return ld_transit(sep, np.full(sep.shape, k), u[0], u[1]) / (1.0 + f)


def bjd(mjd_utc, ra, dec):
    from astropy.time import Time
    from astropy.coordinates import SkyCoord, EarthLocation, solar_system_ephemeris
    import astropy.units as u
    solar_system_ephemeris.set("builtin")
    t = Time(mjd_utc, format="mjd", scale="utc", location=EarthLocation.from_geocentric(0, 0, 0, unit="m"))
    c = SkyCoord(ra * u.deg, dec * u.deg)
    return (t.tdb + t.light_travel_time(c, kind="barycentric")).jd


def main():
    f0, f1, t00, t01, col, rstar, rho, out, ra, dec = sys.argv[1:11]
    t0g = [float(t00), float(t01)]; rstar = float(rstar); rho = float(rho); ra = float(ra); dec = float(dec)
    L = [pd.read_csv(f0), pd.read_csv(f1)]
    W = 3.0
    D = []
    for d, tg in zip(L, t0g):
        t = d.t_h.values; r = d[col].values
        m = np.isfinite(r)
        oot = m & (np.abs(t - tg) > 0.8)
        r = r - np.nanmedian(r[oot]); s = _mad(r[oot])
        D.append(dict(t=t, r=r, s=s, m=m, mjd=d.mjd_mid.values))
    print("per-point scatter (out of event):", [round(100 * x["s"], 3) for x in D], "percent")

    import tlib
    g = (np.arange(25) + 0.5) / 25 * 2 - 1                    # finer disc integration grid (about 490 points) for grazing geometry
    X_, Y_ = np.meshgrid(g, g); m_ = X_ ** 2 + Y_ ** 2 <= 1
    tlib._GRID = (X_[m_], Y_[m_])

    def fit(k, f=0.0, bmax=None, bstarts=None):
        """Least squares at fixed radius ratio k: free b (0 .. bmax), v, two mid-times, two baselines."""
        bmax = (1 + k - 0.01) if bmax is None else bmax
        def res(p):
            out_ = []
            for i, x in enumerate(D):
                w = x["m"] & (np.abs(x["t"] - t0g[i]) < W)
                dt = x["t"][w] - t0g[i] - p[1 + i]
                out_.append((x["r"][w] + model(dt, k, p[5], p[0], f) - p[3 + i]) / x["s"])
            return np.concatenate(out_)
        best = None
        for b0 in (bstarts or [0.1 * bmax, 0.5 * bmax, 0.8 * bmax, 0.95 * bmax]):
            for v0 in (2.0, 3.0):
                try: q = least_squares(res, [v0, 0, 0, 0, 0, b0], bounds=([0.2, -0.5, -0.5, -0.05, -0.05, 0.0], [20, 0.5, 0.5, 0.05, 0.05, bmax]))
                except Exception: continue
                if best is None or q.cost < best.cost: best = q
        return best

    ks = np.r_[np.arange(0.22, 0.50, 0.01), np.arange(0.50, 1.001, 0.05)]
    chi = np.full(len(ks), np.nan); Bf = np.full(len(ks), np.nan); V = np.full(len(ks), np.nan); T0 = np.full((len(ks), 2), np.nan)
    chi_ng = np.full(len(ks), np.nan); V_ng = np.full(len(ks), np.nan); B_ng = np.full(len(ks), np.nan)
    for i, k in enumerate(ks):
        q = fit(k)
        chi[i] = 2 * q.cost; V[i] = q.x[0]; Bf[i] = q.x[5]; T0[i] = q.x[1:3]
        if k < 0.95:
            q = fit(k, bmax=1 - k)                                 # non-grazing only (full disc of the companion on the star)
            chi_ng[i] = 2 * q.cost; V_ng[i] = q.x[0]; B_ng[i] = q.x[5]
    n = sum(int((x["m"] & (np.abs(x["t"] - t0g[i]) < W)).sum()) for i, x in enumerate(D))
    i0 = int(np.nanargmin(chi)); cmin = chi[i0]
    red = cmin / (n - 6); print(f"chi2_min {cmin:.1f} for {n} points; reduced {red:.2f}; delta chi2 values below are divided by it")
    dchi = (chi - cmin) / red; dchi_ng = (chi_ng - cmin) / red
    kb, bb, vb = ks[i0], Bf[i0], V[i0]
    T14 = lambda k, b, v: 2 * np.sqrt(max((1 + k) ** 2 - b ** 2, 0)) / v
    res = dict(n_points=n, chi2_min=float(cmin), chi2_reduced=float(red), k=float(kb), b=float(bb), v_rstar_per_h=float(vb), T14_h=float(T14(kb, bb, vb)),
               depth_model_max=float(model(np.array([0.0]), kb, bb, vb)[0]), u=[U1, U2])
    for lab, lim in (("1sig", 1.0), ("2sig", 4.0), ("3sig", 9.0)):
        m = dchi <= lim
        res[f"k_{lab}"] = [float(ks[m].min()), float(ks[m].max())]; res[f"b_{lab}"] = [float(Bf[m].min()), float(Bf[m].max())]
        res[f"rc_rj_{lab}"] = [float(ks[m].min() * rstar * RSUN_RJ), float(ks[m].max() * rstar * RSUN_RJ)]
        Pd = rho * (1.1013 / V[m]) ** 3
        res[f"P_d_at_rho_{lab}"] = [float(np.nanmin(Pd)), float(np.nanmax(Pd))]
        ng = dchi_ng <= lim
        res[f"non_grazing_allowed_{lab}"] = bool(ng.any())
        if ng.any():
            res[f"k_nongrazing_{lab}"] = [float(ks[ng].min()), float(ks[ng].max())]
            res[f"rc_rj_nongrazing_{lab}"] = [float(ks[ng].min() * rstar * RSUN_RJ), float(ks[ng].max() * rstar * RSUN_RJ)]
            Pn = rho * (1.1013 / V_ng[ng]) ** 3
            res[f"P_d_nongrazing_{lab}"] = [float(np.nanmin(Pn)), float(np.nanmax(Pn))]
    jn = int(np.nanargmin(chi_ng))
    res["best_non_grazing"] = dict(k=float(ks[jn]), b=float(B_ng[jn]), v=float(V_ng[jn]), dchi2=float(dchi_ng[jn]), T14_h=float(T14(ks[jn], B_ng[jn], V_ng[jn])),
                                   rc_rj=float(ks[jn] * rstar * RSUN_RJ), P_d_at_rho=float(rho * (1.1013 / V_ng[jn]) ** 3))
    res["profile_k"] = {f"{k:.2f}": dict(dchi2=float(a_), b=float(b_), v=float(v_), dchi2_non_grazing=(None if not np.isfinite(c_) else float(c_)))
                        for k, a_, b_, v_, c_ in zip(ks, dchi, Bf, V, dchi_ng)}
    # twin binary: equal stars (k = 1, companion as bright as the primary)
    qt = fit(1.0, f=1.0, bstarts=[1.2, 1.4, 1.6])
    res["twin"] = dict(dchi2=float((2 * qt.cost - cmin) / red), b=float(qt.x[5]), v=float(qt.x[0]), T14_h=float(T14(1.0, qt.x[5], qt.x[0])))
    T0b = T0[i0]
    # box model for reference (flat bottom, no limb darkening): trapezoid = uniform disc; use u = 0
    # times of mid-event
    t0 = [t0g[i] + T0b[i] for i in (0, 1)]
    mj = [float(np.interp(t0[i], D[i]["t"], D[i]["mjd"])) for i in (0, 1)]
    # timing uncertainty from the chi2 curvature: refit with t0 offset fixed
    terr = []
    for i in (0, 1):
        x = D[i]; w = x["m"] & (np.abs(x["t"] - t0g[i]) < W)
        offs = np.linspace(-0.06, 0.06, 241); c = []
        for o in offs:
            dt = x["t"][w] - t0[i] - o
            mdl = -model(dt, kb, bb, vb)
            a = np.nanmean(x["r"][w] - mdl)
            c.append(np.sum(((x["r"][w] - mdl - a) / x["s"]) ** 2))
        c = (np.array(c) - min(c)) / red; inside = offs[c <= 1.0]
        terr.append(float(0.5 * (inside.max() - inside.min())))
    try:
        bj = [float(b_) for b_ in bjd(np.array(mj), ra, dec)]
    except Exception as e:      # noqa
        bj = [None, None]; print("BJD conversion failed:", repr(e))
    res.update(t0_h=[float(v) for v in t0], t0_err_h=terr, t0_mjd_utc=mj, t0_bjd_tdb=bj)
    dT = (mj[1] - mj[0]) if bj[0] is None else (bj[1] - bj[0])
    res["delta_t_d"] = float(dT)
    # ---- aliases: P = dT / N; excluded if another transit would fall where the data cover >= 60 percent of it
    T14b = res["T14_h"]
    rows = []
    for N in range(1, 400):
        P = dT / N * 24.0
        seen = 0.0
        for i, x in enumerate(D):
            tt = x["t"][x["m"]]
            for kcyc in range(-40, 41):
                if kcyc == 0: continue
                tc = t0[i] + kcyc * P
                if tc < tt[0] - T14b or tc > tt[-1] + T14b: continue
                nin = ((tt > tc - 0.35 * T14b) & (tt < tc + 0.35 * T14b)).sum()
                nexp = 0.7 * T14b / np.median(np.diff(tt))
                # is a dip of the observed depth present there?
                if nin >= 0.5 * nexp:
                    w = (x["t"] > tc - 0.35 * T14b) & (x["t"] < tc + 0.35 * T14b) & x["m"]
                    fl = (np.abs(x["t"] - tc) > 0.6 * T14b) & (np.abs(x["t"] - tc) < 0.6 * T14b + 1.5) & x["m"] & (np.abs(x["t"] - t0[i]) > 0.6 * T14b)
                    if fl.sum() < 10: continue
                    dip = np.mean(x["r"][fl]) - np.mean(x["r"][w]); e = x["s"] * np.sqrt(1 / w.sum() + 1 / fl.sum())
                    exp_dip = 0.8 * res["depth_model_max"]
                    seen = max(seen, (exp_dip - dip) / e)           # sigma by which the expected dip is missing
        rows.append(dict(N=N, P_h=P, P_d=P / 24.0, missing_transit_sigma=seen, allowed=seen < 3.0))
        if P < 2.0: break
    A = pd.DataFrame(rows)
    # density needed for each alias at the best-fit and 2-sigma range of v (dark companion, circular)
    m2 = dchi <= 4.0
    vmin, vmax = np.nanmin(V[m2]), np.nanmax(V[m2])
    vng = V_ng[jn]
    A["rho_needed_best"] = A.P_d / (1.1013 / vb) ** 3
    A["rho_needed_lo"] = A.P_d / (1.1013 / vmin) ** 3; A["rho_needed_hi"] = A.P_d / (1.1013 / vmax) ** 3
    A["a_over_rs_best"] = A.P_h * vb / (2 * np.pi)
    A.to_csv(out + "_aliases.csv", index=False)
    al = A[A.allowed]
    res["aliases_allowed_P_d_max_min"] = [float(al.P_d.max()), float(al.P_d.min())]
    res["n_aliases_allowed"] = int(len(al)); res["shortest_allowed_P_h"] = float(al.P_h.min())
    res["v_2sig"] = [float(vmin), float(vmax)]
    # aliases whose required density is within a factor 2 of the star's (2-sigma range of v)
    okd = al[(al.rho_needed_lo <= 2.0 * rho) & (al.rho_needed_hi >= rho / 2.0)]
    res["aliases_density_consistent_P_d"] = [float(okd.P_d.min()), float(okd.P_d.max())] if len(okd) else None
    res["n_aliases_density_consistent"] = int(len(okd))
    # ---- any second dip: sliding box of 0.7 T14 against 1.5 h flanks, events masked
    sec = []
    for i, x in enumerate(D):
        tt = x["t"]; best = (0, None, None)
        allv = []
        for tc in tt[::2]:
            if abs(tc - t0[i]) < 1.2 * T14b + 1.5: continue
            w = (np.abs(tt - tc) < 0.35 * T14b) & x["m"]
            fl = (np.abs(tt - tc) > 0.6 * T14b) & (np.abs(tt - tc) < 0.6 * T14b + 1.5) & x["m"]
            if w.sum() < 0.5 * 0.7 * T14b / np.median(np.diff(tt)) or fl.sum() < 40: continue
            dip = np.mean(x["r"][fl]) - np.mean(x["r"][w]); e = x["s"] * np.sqrt(1 / w.sum() + 1 / fl.sum())
            allv.append((tc, dip, e))
        allv = np.array(allv)
        j = np.argmax(allv[:, 1])
        sec.append(dict(date=i, n_positions=int(len(allv)), max_dip=float(allv[j, 1]), at_h=float(allv[j, 0]), formal_err=float(np.median(allv[:, 2])),
                        rms_of_dips=float(np.std(allv[:, 1])), covered_h=[float(allv[:, 0].min()), float(allv[:, 0].max())],
                        offsets_from_event_h=[float(allv[:, 0].min() - t0[i]), float(allv[:, 0].max() - t0[i])]))
    res["second_dip_search"] = sec
    # secondary at phase 0.5 for each allowed alias with coverage
    srows = []
    for _, a_ in al.iterrows():
        P = a_.P_h; vals = []
        for i, x in enumerate(D):
            tt = x["t"]
            for sg in (-1, 1):
                tc = t0[i] + sg * P / 2
                w = (np.abs(tt - tc) < 0.35 * T14b) & x["m"]
                fl = (np.abs(tt - tc) > 0.6 * T14b) & (np.abs(tt - tc) < 0.6 * T14b + 1.5) & x["m"] & (np.abs(tt - t0[i]) > 0.6 * T14b)
                if w.sum() < 0.6 * 0.7 * T14b / np.median(np.diff(tt)) or fl.sum() < 30: continue
                vals.append((np.mean(x["r"][fl]) - np.mean(x["r"][w]), x["s"] * np.sqrt(1 / w.sum() + 1 / fl.sum())))
        if vals:
            v_ = np.array(vals); wgt = 1 / v_[:, 1] ** 2
            srows.append(dict(N=int(a_.N), P_h=P, n_windows=len(vals), sec_depth=float((v_[:, 0] * wgt).sum() / wgt.sum()), sec_err=float(1 / np.sqrt(wgt.sum()))))
    Sx = pd.DataFrame(srows); Sx.to_csv(out + "_secondary.csv", index=False)
    if len(Sx):
        res["secondary_phase05"] = dict(n_aliases_tested=int(len(Sx)), P_h_range=[float(Sx.P_h.min()), float(Sx.P_h.max())],
                                        max_depth=float(Sx.sec_depth.max()), max_snr=float((Sx.sec_depth / Sx.sec_err).max()),
                                        median_err=float(Sx.sec_err.median()), upper_limit_3sig_worst=float((Sx.sec_depth.clip(lower=0) + 3 * Sx.sec_err).max()))
    # ---- sinusoid at the event spacing (ellipsoidal: minima at the events), per date, events masked
    erows = []
    for P in np.arange(9.3, 34.1, 0.5):
        num = den = 0.0
        for i, x in enumerate(D):
            w = x["m"] & (np.abs(x["t"] - t0[i]) > 0.6 * T14b)
            c = -np.cos(2 * np.pi * (x["t"][w] - t0[i]) / P)
            M = np.c_[c, np.ones(w.sum())]
            co, *_ = np.linalg.lstsq(M, x["r"][w], rcond=None)
            cov = np.linalg.inv(M.T @ M) * x["s"] ** 2
            num += co[0] / cov[0, 0]; den += 1 / cov[0, 0]
        erows.append(dict(P_event_h=P, amp=num / den, err=1 / np.sqrt(den)))
    Ex = pd.DataFrame(erows); Ex.to_csv(out + "_sinusoid.csv", index=False)
    res["ellipsoidal_like"] = dict(P_event_h=[9.3, 34.0], amp_min=float(Ex.amp.min()), amp_max=float(Ex.amp.max()), formal_err_median=float(Ex.err.median()))
    json.dump(res, open(out + "_fit.json", "w"), indent=1)
    np.savez(out + "_chi2grid.npz", ks=ks, chi=chi, chi_ng=chi_ng, V=V, B=Bf, V_ng=V_ng, B_ng=B_ng)
    print(json.dumps({k: v for k, v in res.items() if k != "profile_k"}, indent=1))
    for k_, v_ in res["profile_k"].items(): print("k", k_, {a: (None if b is None else round(b, 2)) for a, b in v_.items()})
    print(A[A.allowed].head(30).round(4).to_string())
    print(Sx.round(4).head(40).to_string())
    # ---- figure
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 4, figsize=(19, 4.4))
    for i, x in enumerate(D):
        w = x["m"] & (np.abs(x["t"] - t0[i]) < W)
        ax[i].plot(x["t"][w] - t0[i], 100 * x["r"][w], ".", color="0.45", ms=4)
        xs = np.linspace(-W, W, 600)
        ax[i].plot(xs, -100 * model(xs, kb, bb, vb), "C3-", label=f"dark companion: k = {kb:.2f}, b = {bb:.2f}")
        ax[i].plot(xs, -100 * model(xs, ks[jn], B_ng[jn], V_ng[jn]), "C2-", lw=1, label=f"best non-grazing: k = {ks[jn]:.2f}, b = {B_ng[jn]:.2f} (dchi2 = {dchi_ng[jn]:.1f})")
        ax[i].plot(xs, -100 * model(xs, 1.0, qt.x[5], qt.x[0], 1.0), "C0--", label=f"equal-star grazing eclipse (dchi2 = {res['twin']['dchi2']:.1f})")
        ax[i].set_xlabel("hours from mid-event"); ax[i].set_ylabel("relative flux change (%)")
        ax[i].set_title(f"date {i}: mid-event MJD(UTC) {mj[i]:.5f}"); ax[i].legend(fontsize=7)
    ax[2].plot(ks, dchi, "C3o-", ms=3, label="b free"); ax[2].plot(ks, dchi_ng, "C2s-", ms=3, label="non-grazing only (b <= 1 - k)")
    for lv in (1, 4, 9): ax[2].axhline(lv, color="0.7", lw=0.6)
    ax[2].set_ylim(0, 30); ax[2].set_xlabel("radius ratio k"); ax[2].set_ylabel("delta chi2 (scaled)"); ax[2].legend(fontsize=7)
    ax[2].set_title("limb-darkened fit, profile in k")
    ax[3].plot(A.P_d, A.rho_needed_best, ".", color="0.7", label="excluded aliases (a second transit would have been seen)")
    ax[3].plot(al.P_d, al.rho_needed_best, "C3.", label="allowed aliases")
    ax[3].fill_between(al.P_d, al.rho_needed_lo, al.rho_needed_hi, color="C3", alpha=0.15)
    ax[3].axhspan(rho / 2, rho * 2, color="C0", alpha=0.15, label="stellar density (factor 2)"); ax[3].axhline(rho, color="C0")
    ax[3].set_xscale("log"); ax[3].set_yscale("log"); ax[3].set_xlabel("period (d)"); ax[3].set_ylabel("density needed for the duration (solar)")
    ax[3].legend(fontsize=7); ax[3].set_title("period aliases against stellar density")
    plt.tight_layout(); plt.savefig(out + "_fit.png", dpi=110)


if __name__ == "__main__":
    main()
