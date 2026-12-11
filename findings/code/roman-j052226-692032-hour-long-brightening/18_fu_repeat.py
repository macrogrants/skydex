#!/usr/bin/env python
"""Follow-up step 18 (task 3): does the event repeat, does the star vary otherwise?

Pixel-level light curves of the target in every Roman time series that covers it:
  * program 1018 date B (the event night) and date A (if covered): aperture r = 2 pix on the 121x121 cutouts
    of step 12 (common-mode corrected), with every star of similar magnitude in the cutout as comparison;
  * every other program / filter (step 14): forced aperture flux divided by the summed flux of the control
    stars in the same exposure, normalised to the program-1006 median of that ratio in the same filter.
The event profile (shape of the point-lens fit of the search, amplitude re-fitted on the date-B pixel light
curve) is slid over all data: A_hat(tau), sigma_A(tau) from weighted least squares with the baseline fixed by
the normalisation.  Rules (followup_rules.json, T3): scatter ANOMALOUS above the 97.5th percentile of the
comparison stars; second pulse CLAIMED where A_hat/sigma_A >= 5 and A_hat >= 0.5 A away from the event;
a pulse centred at tau is EXCLUDED where A/sigma_A >= 5 and A_hat < A - 3 sigma_A; a strict period P is
EXCLUDED if t0 + nP (n != 0) falls on an excluded tau.  An achromatic pulse is assumed for the other filters.

Outputs (work/lmc/followup/): lc1018_{name}_d{date}.csv, repeat_{name}_series.csv (all points), repeat_{name}_sets.csv
(time spans, scatter), repeat_{name}_periods.csv (excluded fraction per period bin), repeat_{name}.json, repeat_{name}.png
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(v, "1")
import sys, json, argparse, warnings
import numpy as np, pandas as pd
warnings.simplefilter("ignore")
sys.path.insert(0, os.path.dirname(__file__))
from fu_pix import *
from astropy.time import Time

RES = os.path.join(WORK, "results")


def rsd(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    return 1.4826 * np.median(np.abs(x - np.median(x))) if len(x) > 2 else np.nan


def ap_series(Sr, px, py, r=2.0):
    out = np.full(Sr.n, np.nan); yy, xx = np.mgrid[0:23, 0:23]
    for i in np.where(Sr.ok)[0]:
        ix, iy = int(round(px[i])), int(round(py[i]))
        if ix < 11 or iy < 11 or ix > Sr.S - 12 or iy > Sr.S - 12: continue
        sub = Sr.norm[i][iy - 11:iy + 12, ix - 11:ix + 12].astype(float); dq = Sr.dq[i][iy - 11:iy + 12, ix - 11:ix + 12]
        rr = np.hypot(xx - 11 - (px[i] - ix), yy - 11 - (py[i] - iy))
        if ((dq & BADDQ) > 0)[rr < r + 0.7].any() or not np.isfinite(sub[rr < r + 0.7]).all(): continue
        bk = np.nanmedian(sub[(rr > 6) & (rr < 10) & ((dq & BADDQ) == 0)])
        out[i] = ((sub - bk) * ap_weights(23, 11 + px[i] - ix, 11 + py[i] - iy, r))[rr < r + 0.7].sum() * Sr.zp[i]
    return out


def event_of(name):
    T = RULES["targets"][name]; c = pd.read_csv(os.path.join(RES, "vet_list_cand.csv"))
    return c[(c.det == T["det"]) & (c.date == T["date"]) & (c.sid == T["sid"])].iloc[0]


def scan(mjd, r, sig, tau, shape_fn, hw):
    """A_hat and sigma_A of the profile centred at each tau (baseline fixed at 0)."""
    A = np.full(len(tau), np.nan); sA = np.full(len(tau), np.nan); o = np.argsort(mjd); mjd, r, sig = mjd[o], r[o], sig[o]
    for k, tc in enumerate(tau):
        lo, hi = np.searchsorted(mjd, [tc - hw, tc + hw])
        if hi <= lo: continue
        s = shape_fn(mjd[lo:hi] - tc); w = 1 / sig[lo:hi] ** 2; d = (w * s * s).sum()
        if d <= 0: continue
        A[k] = (w * s * r[lo:hi]).sum() / d; sA[k] = 1 / np.sqrt(d)
    return A, sA


if __name__ == "__main__":
    ap_ = argparse.ArgumentParser(); ap_.add_argument("--names", default="c46793,c8186,c11128"); a = ap_.parse_args()
    for name in a.names.split(","):
        T = RULES["targets"][name]; e = event_of(name); J = dict(name=name); allpts = []; sets = []
        # ---------------- 1018 pixel-level series
        mjd0 = None; shape_fn = None; fwhm_d = None
        for date in (1, 0):
            if not os.path.exists(os.path.join(CUT, f"big_{name}_d{date}.npz")): continue
            Sr = Series(name, date); st = Sr.stars(); tm = float(st.loc[st.row == Sr.row, "mag"].iloc[0]) if Sr.row is not None else float(e.mag)
            f = ap_series(Sr, Sr.tx, Sr.ty)
            if date == 1:
                ti = np.arange(Sr.n, dtype=float); mjd0 = float(np.interp(e.i0, ti, Sr.mjd)); fwhm_d = 2 * e.hwhm * DT_H / 24
                tE_d = e.tE * DT_H / 24; u0 = e.u0; den = pspl_A(u0) - 1
                shape_fn = lambda dt, tE_d=tE_d, u0=u0, den=den: (pspl_A(np.sqrt(u0 ** 2 + (dt / tE_d) ** 2)) - 1) / den
            inev = np.abs(Sr.mjd - mjd0) < 1.5 * fwhm_d
            base = np.nanmedian(f[~inev]); r = f / base - 1; sg = rsd(r[~inev])
            cmp_rows = []
            for width in (0.5, 1.0, 1.5, 2.5):
                cs = st[((st.mag - tm).abs() <= width) & (st.nn >= 0.5) & (np.maximum(st.dx.abs(), st.dy.abs()) < Sr.c0 - 13) & (st.row != Sr.row)]
                if len(cs) >= 8: break
            C = {}
            for _, s in cs.iterrows():
                x, y = Sr.star_xy(int(s.row)); fc = ap_series(Sr, x, y)
                if np.isfinite(fc).sum() < 0.8 * Sr.ok.sum(): continue
                rc = fc / np.nanmedian(fc) - 1; C[int(s.sid)] = rc; cmp_rows.append(dict(sid=int(s.sid), mag=s.mag, rsd=rsd(rc[~inev]), rsd_x_flux=rsd(rc[~inev]) * 10 ** (-0.4 * (s.mag - tm))))
            cmp_ = pd.DataFrame(cmp_rows)
            # the comparison scatter is compared at fixed flux: relative scatter scaled to the target's flux
            pct = float((cmp_.rsd_x_flux < sg).mean() * 100) if len(cmp_) else np.nan
            Fp = np.array(Sr.set["psf"][Sr.row], "f8") / Sr.cm if Sr.row is not None else np.full(Sr.n, np.nan); Fe = np.array(Sr.set["err"][Sr.row], "f8") if "err" in Sr.set else np.full(Sr.n, np.nan)
            ifl = np.array(Sr.set["iflag"][Sr.row]) if Sr.row is not None else np.zeros(Sr.n, int); pfl = np.array(Sr.set["pflag"][Sr.row]) if Sr.row is not None else np.zeros(Sr.n, int)
            ensemble = np.nanmedian(np.array(list(C.values())), axis=0) if len(C) >= 3 else np.zeros(Sr.n)
            pd.DataFrame(dict(exp=Sr.exp, mjd=Sr.mjd, t_h=Sr.t, ok=Sr.ok, ap_nJy=f, ap_ratio=f / base, ap_err_ratio=sg, psf_nJy=Fp, psf_ratio=Fp / np.nanmedian(Fp[~inev]), image_flags=ifl, psf_flags=pfl,
                              comparison_median_ratio=1 + ensemble, common_mode=Sr.cm)).to_csv(os.path.join(FU, f"lc1018_{name}_d{date}.csv"), index=False)
            g = np.isfinite(r)
            allpts.append(pd.DataFrame(dict(set=f"1018 date {'AB'[date]} F146", program="1018", filt="F146", mjd=Sr.mjd[g], r=r[g], sig=sg)))
            sets.append(dict(set=f"1018 date {'AB'[date]}", filt="F146", n=int(g.sum()), utc_start=Time(Sr.mjd[g].min(), format="mjd").isot, utc_end=Time(Sr.mjd[g].max(), format="mjd").isot, mjd_start=float(Sr.mjd[g].min()), mjd_end=float(Sr.mjd[g].max()),
                             target_rsd=float(sg), n_comparison=int(len(cmp_)), comparison_mag_halfwidth=width, comparison_rsd_median_at_target_flux=float(cmp_.rsd_x_flux.median()) if len(cmp_) else np.nan,
                             scatter_percentile=pct, anomalous=bool(pct > 97.5), note="event window excluded from the scatter" if date == 1 else ""))
            if date == 1:
                Aev, sAev = scan(Sr.mjd[g], r[g], np.full(g.sum(), sg), np.array([mjd0]), shape_fn, 2.5 * fwhm_d); A_ev = float(Aev[0]); J.update(event_mjd=mjd0, event_fwhm_h=fwhm_d * 24, event_amplitude_fraction=A_ev, event_amplitude_err=float(sAev[0]))
                # comparison stars through the same scan: false-alarm control
                taus = np.arange(Sr.mjd.min(), Sr.mjd.max(), 2 / 1440.0); fa = []
                for sid, rc in C.items():
                    gg = np.isfinite(rc); Ac, sc_ = scan(Sr.mjd[gg], rc[gg], np.full(gg.sum(), rsd(rc)), taus, shape_fn, 2.5 * fwhm_d); fa.append(np.nanmax(Ac / sc_))
                J["comparison_max_snr_date_B"] = [float(x) for x in fa]
        # ---------------- other programs
        E = pd.read_csv(os.path.join(FU, f"forced_{name}_exposures.csv"), dtype={"program": str}); E = E[E.status == "ok"]
        O = pd.read_csv(os.path.join(FU, f"forced_{name}_objects.csv"), dtype={"program": str}).merge(E[["expname", "filt", "njy_per_dn", "mjd_mid", "exptime"]], on="expname")
        O["f"] = O.ap_dn * O.njy_per_dn; O = O[~O.dq_bad & np.isfinite(O.f)]
        ctl = O[O.obj.str.startswith("control")]; nctl = ctl.obj.nunique()
        cs_ = ctl.groupby("expname").f.agg(["sum", "count"]); full = cs_[cs_["count"] == nctl]["sum"]
        def ratio_series(obj):
            q = O[O.obj == obj].set_index("expname"); q = q[q.index.isin(full.index)].copy()
            other = full.reindex(q.index).values - (q.f.values if obj.startswith("control") else 0.0)
            q["q"] = q.f.values / other; return q
        def normalise(q):
            med = q[q.program == "1006"].groupby("filt").q.median(); q = q[q.filt.isin(med.index)].copy(); q["r"] = q.q / q.filt.map(med) - 1
            s6 = q[q.program == "1006"].groupby("filt").r.apply(rsd); q["sig"] = q.filt.map(s6)
            for (p, f_), g in q.groupby(["program", "filt"]):
                if p != "1006": q.loc[g.index, "sig"] = max(rsd(g.r) if len(g) >= 5 else 0.0, 1.5 * s6.get(f_, np.nan) * np.sqrt(66.4 / float(g.exptime.iloc[0]))) if len(g) < 5 else max(rsd(g.r), s6.get(f_, np.nan) * 0.7)
            return q
        qt = normalise(ratio_series("target")); qc = {o: normalise(ratio_series(o)) for o in sorted(ctl.obj.unique())}
        qt = qt[np.isfinite(qt.sig) & (qt.sig > 0) & (qt.sig < 0.5)]
        for (p, f_), g in qt.groupby(["program", "filt"]):
            crs = [rsd(c[(c.program == p) & (c.filt == f_)].r) for c in qc.values()]
            crs = [x for x in crs if np.isfinite(x)]
            sets.append(dict(set=f"{p}", filt=f_, n=len(g), utc_start=Time(g.mjd_mid.min(), format="mjd").isot, utc_end=Time(g.mjd_mid.max(), format="mjd").isot, mjd_start=float(g.mjd_mid.min()), mjd_end=float(g.mjd_mid.max()),
                             target_rsd=float(rsd(g.r)) if len(g) > 2 else np.nan, n_comparison=len(crs), comparison_rsd_median_at_target_flux=float(np.median(crs)) if crs else np.nan,
                             scatter_percentile=float(np.mean(np.array(crs) < rsd(g.r)) * 100) if crs and len(g) > 2 else np.nan, mean_excess=float(g.r.mean()), mean_excess_err=float(g.sig.iloc[0] / np.sqrt(len(g))),
                             anomalous=False, note="scatter percentile among the control stars of step 14 (few stars: coarse)"))
            allpts.append(pd.DataFrame(dict(set=f"{p} {f_}", program=p, filt=f_, mjd=g.mjd_mid.values, r=g.r.values, sig=g.sig.values)))
        P = pd.concat(allpts, ignore_index=True).sort_values("mjd"); P.to_csv(os.path.join(FU, f"repeat_{name}_series.csv"), index=False)
        Sx = pd.DataFrame(sets); Sx.to_csv(os.path.join(FU, f"repeat_{name}_sets.csv"), index=False)
        # ---------------- scan for other pulses and excluded pulse times
        A_ev = J["event_amplitude_fraction"]; hw = 2.5 * fwhm_d
        nights = []; m = P.mjd.values; o = np.argsort(m); edges = np.where(np.diff(m[o]) > 0.25)[0]; starts = np.r_[m[o][0], m[o][edges + 1]]; ends = np.r_[m[o][edges], m[o][-1]]
        tau = np.concatenate([np.arange(s - hw, e_ + hw, 1.0 / 1440) for s, e_ in zip(starts, ends)])
        Ah, sA = scan(P.mjd.values, P.r.values, P.sig.values, tau, shape_fn, hw)
        snr = Ah / sA; away = np.abs(tau - mjd0) > 2 * fwhm_d
        claimed = away & (snr >= 5) & (Ah >= 0.5 * A_ev)
        excl = away & (A_ev / sA >= 5) & (Ah < A_ev - 3 * sA)
        J["second_pulse"] = dict(claimed=bool(claimed.any()), max_snr_away_from_event=float(np.nanmax(np.where(away, snr, np.nan))), at_mjd=float(tau[np.nanargmax(np.where(away, snr, -np.inf))]),
                                 A_hat_there=float(Ah[np.nanargmax(np.where(away, snr, -np.inf))]), snr_at_event=float(np.nanmax(np.where(~away, snr, np.nan))),
                                 hours_where_a_repeat_is_excluded=float(excl.sum() / 60.0), hours_scanned=float(np.isfinite(snr).sum() / 60.0))
        # control stars of step 14 through the same scan on the non-1018 data (false-alarm check)
        fa2 = {}
        for o_, c in qc.items():
            c = c[np.isfinite(c.sig) & (c.sig > 0)]
            if len(c) < 20: continue
            Ac, sc_ = scan(c.mjd_mid.values, c.r.values, c.sig.values, tau, shape_fn, hw); fa2[o_] = float(np.nanmax(Ac / sc_))
        J["control_max_snr_other_programs"] = fa2
        # excluded intervals
        iv = []; k = 0; idx = np.where(excl)[0]
        if len(idx):
            br = np.where(np.diff(tau[idx]) > 1.5 / 1440)[0]; s_ = np.r_[idx[0], idx[br + 1]]; e_ = np.r_[idx[br], idx[-1]]
            iv = [(float(tau[i]), float(tau[j])) for i, j in zip(s_, e_)]
        J["excluded_pulse_time_intervals_mjd"] = iv
        # periods
        rows = []; ex_tau = np.sort(tau[excl]); tmin, tmax = tau.min(), tau.max()
        def p_excl(Pd):
            n1 = int(np.ceil((tmin - mjd0) / Pd)); n2 = int(np.floor((tmax - mjd0) / Pd)); n = np.arange(n1, n2 + 1); n = n[n != 0]
            if not len(n) or not len(ex_tau): return False
            tt = mjd0 + n * Pd; k = np.clip(np.searchsorted(ex_tau, tt), 1, len(ex_tau) - 1)
            return bool((np.minimum(np.abs(ex_tau[k] - tt), np.abs(ex_tau[k - 1] - tt)) < 0.6 / 1440).any())
        edges_p = 10 ** np.arange(np.log10(0.05), 3.0001, 0.1)
        for lo, hi in zip(edges_p[:-1], edges_p[1:]):
            ps = np.exp(np.linspace(np.log(lo), np.log(hi), 400, endpoint=False)); fr = np.mean([p_excl(p) for p in ps])
            rows.append(dict(period_lo_d=lo, period_hi_d=hi, fraction_excluded=float(fr)))
        PR = pd.DataFrame(rows); PR.to_csv(os.path.join(FU, f"repeat_{name}_periods.csv"), index=False)
        dec = []
        for lo in (0.05, 0.1, 1, 10, 100):
            hi = min(lo * 10, 1000) if lo != 0.05 else 0.1
            q = PR[(PR.period_lo_d >= lo * 0.999) & (PR.period_hi_d <= hi * 1.001)]; dec.append(dict(period_range_d=[lo, hi], fraction_excluded=float(q.fraction_excluded.mean())))
        J["periods_excluded_by_range"] = dec
        fine = np.exp(np.linspace(np.log(0.05), np.log(1000), 40000)); fe = np.array([p_excl(p) for p in fine])
        J["shortest_period_not_excluded_d"] = float(fine[~fe].min()) if (~fe).any() else None
        J["sets"] = sets
        json.dump(J, open(os.path.join(FU, f"repeat_{name}.json"), "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
        pd.set_option("display.width", 250)
        print(f"== {name}: event MJD {mjd0:.4f}, FWHM {fwhm_d * 24:.2f} h, amplitude {A_ev:.4f} +- {J['event_amplitude_err']:.4f}")
        print(Sx[["set", "filt", "n", "utc_start", "utc_end", "target_rsd", "comparison_rsd_median_at_target_flux", "scatter_percentile", "n_comparison"] + (["mean_excess", "mean_excess_err"] if "mean_excess" in Sx else [])].round(4).to_string())
        print(json.dumps({k: J[k] for k in ("second_pulse", "comparison_max_snr_date_B", "control_max_snr_other_programs", "periods_excluded_by_range", "shortest_period_not_excluded_d")}, default=float)[:2500], flush=True)
        # figure
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        grp = [(s, e_) for s, e_ in zip(starts, ends)]; fig, axs = plt.subplots(2, len(grp), figsize=(4.2 * len(grp), 6.5), squeeze=False)
        for k, (s, e_) in enumerate(grp):
            q = P[(P.mjd >= s - 1e-6) & (P.mjd <= e_ + 1e-6)]
            for fl, g in q.groupby("set"): axs[0, k].errorbar((g.mjd - s) * 24, g.r, yerr=g.sig, fmt=".", ms=3, lw=0.4, label=fl)
            axs[0, k].axhline(0, color="gray", lw=0.5); axs[0, k].set_title(Time(s, format="mjd").isot[:16], fontsize=9); axs[0, k].legend(fontsize=5, ncol=2); axs[0, k].set_ylim(-0.3, 0.3)
            g2 = (tau >= s - hw) & (tau <= e_ + hw); axs[1, k].plot((tau[g2] - s) * 24, snr[g2], "k-", lw=0.7); axs[1, k].plot((tau[g2] - s) * 24, A_ev / sA[g2], "C0:", lw=0.7)
            axs[1, k].axhline(5, color="C3", lw=0.5); axs[1, k].set_xlabel("hours"); axs[1, k].set_ylim(-8, 12)
        axs[0, 0].set_ylabel("relative flux excess"); axs[1, 0].set_ylabel("matched-filter S/N (black), expected for a repeat (blue dots)")
        fig.suptitle(f"{name}: all Roman time series at the position (18_fu_repeat.py)"); fig.tight_layout(); fig.savefig(os.path.join(FU, f"repeat_{name}.png"), dpi=110); plt.close(fig)
