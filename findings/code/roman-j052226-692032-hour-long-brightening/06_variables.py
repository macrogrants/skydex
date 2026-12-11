#!/usr/bin/env python
"""Step 6: blind variable-star detection, recovery of known OGLE variables, and by-catch.

A star is flagged "variable" WITHOUT any external information if it is a searched (C1) star
and has matched-filter trigger S_pos >= 8 or S_neg >= 8, or von Neumann ratio eta < 1.2
(smooth variability).  The flagged list is then compared with the OGLE-IV Collection of
Variable Stars (LMC: RR Lyr, delta Sct, eclipsing/ellipsoidal, Cepheids) to measure the
recovery fraction, and Lomb-Scargle periods are compared with OGLE periods.

Outputs (work/lmc/results/): ogle_match.csv, ogle_recovery.csv, ogle_period_recovery.csv,
variables_flagged.parquet, bycatch_periodic.csv, bycatch_eclipses.csv, bycatch_flares.csv
"""
import os, sys, glob, json, importlib.util
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(__file__))
from common import *
spec = importlib.util.spec_from_file_location("eff", os.path.join(os.path.dirname(__file__), "05_efficiency.py"))
eff = importlib.util.module_from_spec(spec); spec.loader.exec_module(eff)
SEARCH, RES, C = eff.SEARCH, eff.RES, eff.C
ETA_VAR = 1.2
MATCH_ARCSEC = 0.5


def xyz(ra, dec):
    ra, dec = np.radians(ra), np.radians(dec)
    return np.c_[np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)]


def sky_match(ra1, dec1, ra2, dec2, radius_arcsec):
    """nearest neighbour in (ra2,dec2) for each (ra1,dec1); returns index (-1 if none) and sep."""
    t = cKDTree(xyz(ra2, dec2))
    d, j = t.query(xyz(ra1, dec1), distance_upper_bound=2 * np.sin(np.radians(radius_arcsec / 3600) / 2))
    ok = np.isfinite(d)
    return np.where(ok, j, -1), np.where(ok, np.degrees(2 * np.arcsin(np.clip(d, 0, 2) / 2)) * 3600, np.nan)


def ls_period(t_h, r, fmin, fmax=200.0, nf=6000):
    """Lomb-Scargle best period (days) and peak power for one light curve."""
    from astropy.timeseries import LombScargle
    g = np.isfinite(r)
    if g.sum() < 30: return np.nan, np.nan, np.nan
    t = t_h[g] / 24.0
    f = np.linspace(fmin, fmax, nf)
    ls = LombScargle(t, r[g])
    p = ls.power(f, method="fast")
    k = int(np.argmax(p))
    try: fap = float(ls.false_alarm_probability(p[k], minimum_frequency=fmin, maximum_frequency=fmax, method="baluev"))
    except Exception: fap = np.nan
    return 1.0 / f[k], float(p[k]), fap


def _ls_set(job):
    det, date, sids = job
    L = np.load(os.path.join(SEARCH, f"{det}_d{date}_lc.npz"))
    pos = {int(s): k for k, s in enumerate(L["sid"])}
    t = L["t"]; span = (t.max() - t.min()) / 24.0; R = L["r"]
    out = []
    for sid in sids:
        k = pos.get(int(sid))
        if k is None: out.append((det, date, sid, np.nan, np.nan, np.nan, np.nan)); continue
        r = R[k]
        P, pw, fap = ls_period(t, r, fmin=1.0 / span)
        amp = float(np.nanpercentile(r, 97.5) - np.nanpercentile(r, 2.5))
        out.append((det, date, sid, P, pw, fap, amp))
    return out


if __name__ == "__main__":
    import argparse
    _ap = argparse.ArgumentParser(); _ap.add_argument("--nproc", type=int, default=8); _a = _ap.parse_args()
    st = eff.stars_all()
    st["c1"] = st.qual & eff.c1_mask(st)
    st["flag_var"] = st.c1 & ((st.S_pos >= 8) | (st.S_neg >= 8) | (st.eta < ETA_VAR))
    print("searched stars per date:", st.groupby("date").c1.sum().to_dict())
    print("blind-flagged variable fraction per date:", (st[st.c1].groupby("date").flag_var.mean()).round(4).to_dict())
    print("  by criterion (date: S_pos>=8, S_neg>=8, eta<1.2):",
          {d: (int((g.S_pos >= 8).sum()), int((g.S_neg >= 8).sum()), int((g.eta < ETA_VAR).sum())) for d, g in st[st.c1].groupby("date")})
    og = pd.read_csv(os.path.join(WORK, "ext", "ogle_lmc_field.csv"))
    # ---- astrometric zero point check with all OGLE stars against date-B searched stars
    rows = []
    for date in (0, 1):
        s = st[(st.date == date) & st.qual].reset_index(drop=True)
        j, sep = sky_match(og.ra.values, og.dec.values, s.ra.values, s.dec.values, 1.5)
        ok = j >= 0
        dra = (s.ra.values[j[ok]] - og.ra.values[ok]) * np.cos(np.radians(og.dec.values[ok])) * 3600
        ddec = (s.dec.values[j[ok]] - og.dec.values[ok]) * 3600
        print(f"date {date}: OGLE-Roman offsets (arcsec) median dRA*cos {np.median(dra):+.3f}, dDec {np.median(ddec):+.3f}, "
              f"robust scatter {1.4826 * np.median(np.abs(dra - np.median(dra))):.3f} / {1.4826 * np.median(np.abs(ddec - np.median(ddec))):.3f}  (n={ok.sum()})")
        # final match after removing the median offset
        j, sep = sky_match(og.ra.values + np.median(dra) / 3600 / np.cos(np.radians(og.dec.values)), og.dec.values + np.median(ddec) / 3600,
                           s.ra.values, s.dec.values, MATCH_ARCSEC)
        ok = j >= 0
        m = og[ok].copy()
        for c in ("det", "sid", "mag", "sigma", "S_pos", "S_neg", "eta", "c1", "flag_var", "x", "y"):
            m[c] = s[c].values[j[ok]]
        m["sep"] = sep[ok]; m["date"] = date
        rows.append(m)
    om = pd.concat(rows, ignore_index=True)
    om.to_csv(os.path.join(RES, "ogle_match.csv"), index=False)
    # ---- recovery fractions
    om["pbin"] = pd.cut(om.period, [0, 0.1, 0.3, 1.0, 3.0, 1e4], labels=["P<0.1d", "0.1-0.3d", "0.3-1d", "1-3d", ">3d"])
    rec = []
    for date in (0, 1):
        g = om[(om.date == date) & om.c1]
        for keys, h in list(g.groupby(["cls"])) + list(g.groupby(["cls", "subtype"])) + list(g.groupby(["cls", "pbin"], observed=True)):
            rec.append(dict(date=date, group="/".join(str(k) for k in (keys if isinstance(keys, tuple) else (keys,))),
                            n_ogle_on_searched_stars=len(h), n_flagged=int(h.flag_var.sum()), recovery=float(h.flag_var.mean()),
                            median_amp_I=float(h.amp_I.median()), median_Imag=float(h.Imag.median())))
    rec = pd.DataFrame(rec); rec.to_csv(os.path.join(RES, "ogle_recovery.csv"), index=False)
    pd.set_option("display.width", 220)
    print(rec.round(3).to_string())
    bg = st[st.c1].groupby("date").flag_var.mean()
    print("background flag rate (all searched stars):", bg.round(4).to_dict())

    # ---- Lomb-Scargle on all flagged stars
    fl = st[st.flag_var].copy()
    import multiprocessing as mp
    jobs = [(det, date, g.sid.values) for (det, date), g in fl.groupby(["det", "date"])]
    with mp.get_context("fork").Pool(_a.nproc) as pool:
        per = [r for rr in pool.map(_ls_set, jobs) for r in rr]
    per = pd.DataFrame(per, columns=["det", "date", "sid", "P_ls", "ls_power", "ls_fap", "amp_p2p"])
    fl = fl.merge(per, on=["det", "date", "sid"], how="left")
    omk = om[["det", "date", "sid", "ogle_id", "cls", "subtype", "period", "amp_I", "Imag", "sep"]]
    fl = fl.merge(omk, on=["det", "date", "sid"], how="left")
    fl.to_parquet(os.path.join(RES, "variables_flagged.parquet"))
    # period recovery for OGLE variables with P < 0.6 d on date B (21.2 h) and P < 0.2 d on date A
    pr = []
    for date, pmax in ((1, 0.6), (0, 0.2)):
        g = fl[(fl.date == date) & fl.ogle_id.notna() & (fl.period < pmax)]
        span = 21.2 / 24 if date == 1 else 6.9 / 24
        for cls, h in g.groupby("cls"):
            fo = 1 / h.period.values; fls = 1 / h.P_ls.values
            okp = np.abs(fls - fo) < 0.6 / span
            if cls == "ecl": okp |= np.abs(fls - 2 * fo) < 0.6 / span
            ntot = int(((om.date == date) & om.c1 & (om.cls == cls) & (om.period < pmax)).sum())
            pr.append(dict(date=date, cls=cls, pmax_d=pmax, n_ogle_on_searched_stars=ntot, n_flagged=len(h), n_period_match=int(okp.sum()),
                           frac_period_match_of_flagged=float(okp.mean()) if len(h) else np.nan,
                           frac_period_match_of_all=float(okp.sum() / ntot) if ntot else np.nan))
    pr = pd.DataFrame(pr); pr.to_csv(os.path.join(RES, "ogle_period_recovery.csv"), index=False)
    print("\nPeriod recovery (LS period within 0.6/T of OGLE frequency; eclipsing also at 2f):"); print(pr.round(3).to_string())

    # ---- blind recovery of the one variable already published from these data by another group (Skydex finding
    # roman-lmc-15min-ir-variable: P = 15.17356 min at RA 80.382557, Dec -69.180780).  Nothing in the pipeline
    # knows this position; here we only look up what the pipeline did with the nearest catalogued stars.
    KRA, KDEC, KP = 80.382557, -69.180780, 15.17356 / 1440.0
    kr = []
    for date in (0, 1):
        s_ = st[st.date == date]
        sep = np.hypot((s_.ra.values - KRA) * np.cos(np.radians(KDEC)), s_.dec.values - KDEC) * 3600
        for i in np.where(sep < 1.0)[0]:
            r_ = s_.iloc[i]
            f_ = fl[(fl.det == r_.det) & (fl.date == date) & (fl.sid == r_.sid)]
            P_ = float(f_.P_ls.iloc[0]) if len(f_) else np.nan
            kr.append(dict(date="AB"[date], det=r_.det, sid=int(r_.sid), sep_arcsec=float(sep[i]), mag=float(r_.mag), quality=bool(r_.qual), searched=bool(r_.c1),
                           sigma=float(r_.sigma), S_pos=float(r_.S_pos), S_neg=float(r_.S_neg), eta=float(r_.eta), blind_flagged=bool(r_.flag_var),
                           P_ls_min=P_ * 1440 if np.isfinite(P_) else np.nan, ls_fap=float(f_.ls_fap.iloc[0]) if len(f_) else np.nan,
                           amp_p2p=float(f_.amp_p2p.iloc[0]) if len(f_) else np.nan,
                           period_recovered=bool(np.isfinite(P_) and abs(1 / P_ - 1 / KP) < 0.6 / ((21.0 if date else 6.9) / 24))))
    # periodogram of those stars from the common-mode-corrected raw PSF flux (they are not flagged, so no
    # detrended light curve was saved): is there any power at the published period?
    from lcsearch import load_set
    from astropy.timeseries import LombScargle
    for r_ in kr:
        try:
            dnum = "AB".index(r_["date"]); S_ = load_set(r_["det"], dnum, names=("psf", "pflag", "iflag"))
            ep_ = pd.read_csv(os.path.join(SEARCH, f"{r_['det']}_d{dnum}_epochs.csv"))
            row_ = int(S_["ref"][S_["ref"].sid == r_["sid"]].index[0])
            F_ = np.array(S_["psf"][row_], "f8") / (1 + ep_.cm.values); g_ = np.isfinite(F_) & ~ep_.bad.values
            y_ = F_ / np.nanmedian(F_[g_]) - 1; t_ = S_["t"] / 24.0
            ls_ = LombScargle(t_[g_], y_[g_]); fr_ = np.linspace(2, 300, 30000); pw_ = ls_.power(fr_); kb_ = int(np.argmax(pw_))
            f0_ = 1 / KP; pk_ = float(ls_.power(np.linspace(f0_ - 1.5, f0_ + 1.5, 301)).max())
            r_.update(raw_best_period_min=1440 / fr_[kb_], raw_best_power=float(pw_[kb_]), raw_best_fap=float(ls_.false_alarm_probability(pw_[kb_])),
                      raw_power_at_known_period=pk_, raw_fap_at_known_period=float(ls_.false_alarm_probability(pk_)))
        except Exception as ex_:
            r_["raw_periodogram_error"] = repr(ex_)
    kr = pd.DataFrame(kr); kr.to_csv(os.path.join(RES, "skydex_known_variable.csv"), index=False)
    print("\nBlind recovery of the published 15.17-min variable (catalogued stars within 1 arcsec of its position):")
    print(kr.round(4).to_string() if len(kr) else "  position not on a searched detector / no catalogued star within 1 arcsec")

    # ---- by-catch: periodic short-period variables (date B, >= 2.5 cycles, highly significant)
    b = fl[(fl.date == 1) & (fl.ls_fap < 1e-10) & (fl.P_ls < 21.2 / 24 / 2.5) & (fl.eta < ETA_VAR)].copy()
    b["known_ogle"] = b.ogle_id.notna()
    b = b.sort_values("ls_power", ascending=False)
    b[["det", "sid", "ra", "dec", "mag", "sigma", "P_ls", "ls_power", "ls_fap", "amp_p2p", "eta", "S_pos", "S_neg", "ogle_id", "cls", "subtype", "period", "known_ogle"]].to_csv(
        os.path.join(RES, "bycatch_periodic.csv"), index=False)
    print(f"\nby-catch periodic (date B, P<{21.2 / 2.5:.1f} h, FAP<1e-10, eta<1.2): {len(b)}; in OGLE: {int(b.known_ogle.sum())}; not in OGLE OCVS: {int((~b.known_ogle).sum())}")
    print(b.groupby(b.cls.fillna("not in OGLE")).size().to_string())
    # ---- by-catch: eclipse-like dips = flux-inverted survivors
    pinv = os.path.join(RES, "evaluated_inv.parquet")
    if os.path.exists(pinv):
        inv = pd.read_parquet(pinv); e = inv[inv.pass_E | inv.pass_refined].merge(omk, on=["det", "date", "sid"], how="left")
        e["depth_frac"] = e.a * e.sigma; e["fwhm_h"] = 2 * e.hwhm * 1.9466 / 60
        e[["det", "date", "sid", "ra", "dec", "mag", "i0", "fwhm_h", "depth_frac", "dchi2", "S_neg", "ap_ratio", "ogle_id", "cls", "subtype", "period"]].to_csv(
            os.path.join(RES, "bycatch_eclipses.csv"), index=False)
        print(f"\nby-catch eclipse-like dips (inverted-sample survivors of selection E or refined): {len(e)}; by date {e.groupby('date').size().to_dict()}; with OGLE match: {int(e.ogle_id.notna().sum())}")
    # ---- by-catch: flare-like events (fast rise, exponential decay), real sample
    preal = os.path.join(RES, "evaluated_real.parquet")
    if os.path.exists(preal):
        re_ = pd.read_parquet(preal)
        # flare-like: asymmetric (slow decay preferred), flare template beats the symmetric PSPL, a run of
        # points (>= 3 points above 2 sigma inside the FWHM, peak >= 3 sigma), >= 20 baseline points before and after,
        # quiet out-of-event residuals, confirmed in aperture photometry
        f = re_[re_.ok_C1 & re_.ok_C2 & re_.ok_C3 & re_.ok_C5 & re_.ok_C9 & (re_.dchi2_flare_minus_pspl < -20) & (re_.dchi2_skew > 9) & (re_.skew_best > 1) &
                (re_.n_pts2 >= 3) & (re_.a >= 3) & (re_.mad_out <= C["mad_out_max"])].merge(omk, on=["det", "date", "sid"], how="left")
        f["peak_frac"] = f.a * f.sigma
        f[["det", "date", "sid", "ra", "dec", "mag", "flare_i1", "flare_tau", "peak_frac", "dchi2", "dchi2_flare_minus_pspl", "dchi2_skew", "skew_best", "asym_res", "n_pts2", "drift_pix", "ap_ratio", "ogle_id", "cls"]].to_csv(
            os.path.join(RES, "bycatch_flares.csv"), index=False)
        print(f"\nby-catch flare-like (real sample; flare template better than PSPL by >20, slow-decay skew preferred by >9): {len(f)}; by date {f.groupby('date').size().to_dict()}")
