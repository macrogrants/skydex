#!/usr/bin/env python
"""Follow-up step 17 (task 2): what is the source?

  A. Spectral energy distribution from the forced photometry of step 14 (program 1006, eight filters; other
     programs listed separately), aperture r = 2 pix corrected with the aperture/PSF-flux ratio of catalogued
     stars in the same exposures; DETECTED if flux/error >= 5, else 3 sigma upper limit.  Validation on the
     control stars (forced vs catalogue flux) and on the empty positions.
  B. Fits: (i) a reddened LMC star: the 8-band SEDs of the field stars around the target (they ARE at the LMC
     distance) times a CCM (R_V = 3.1) extinction curve with free A_V >= 0 and a magnitude offset with a
     0.15 mag Gaussian prior; (ii) M/L/T dwarf and subdwarf SpeX-prism standards through the Roman filters,
     free normalisation, A_V free in [0, 0.3] (foreground) and in [0, 5] (reported separately).
     A model is EXCLUDED if delta chi2 >= 25 against the best model and its reduced chi2 > 3 (5% error floor).
  C. Is it point-like: concentration flux(r<=1 pix)/flux(r<=3 pix) in the 1018 date-B exposures against stars
     of similar magnitude in the same cutout; a synthetic compact galaxy (PSF convolved with a Gaussian of
     FWHM 0.15 arcsec) injected at the same flux is the control that must fail.
  D. Motion: catalogue PSF positions in every exposure of every program, in a local frame defined per
     exposure by the stars within 8 arcsec; linear motion (and parallax) with uncertainties taken from the
     same fit applied to comparison stars of similar magnitude.

Outputs (work/lmc/followup/): sed_{name}.csv, sedfit_{name}.csv, sed_{name}.json, sed_{name}.png,
pointlike_{name}.csv, astrom_{name}_epochs.csv, astrom_{name}_fits.csv
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(v, "1")
import sys, json, argparse, warnings
import numpy as np, pandas as pd
warnings.simplefilter("ignore")
sys.path.insert(0, os.path.dirname(__file__))
from fu_pix import *
from astropy.io import fits
from astropy.time import Time
from astropy.coordinates import get_body_barycentric

TPL = os.path.join(FU, "templates")
FILTS = ["F062", "F087", "F106", "F129", "F146", "F158", "F184", "F213"]
C_A = 2.99792458e18


def rsd(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    return 1.4826 * np.median(np.abs(x - np.median(x))) if len(x) > 2 else np.nan


def ab(f): return -2.5 * np.log10(np.maximum(f, 1e-9) * 1e-9 / 3631.0)


def filt_curve(fid):
    d = np.loadtxt(os.path.join(TPL, f"filter_{fid}.dat")); return d[:, 0], d[:, 1]


def ccm(wl_A, rv=3.1):
    x = 1e4 / np.asarray(wl_A, float); a = np.zeros_like(x); b = np.zeros_like(x)
    ir = x < 1.1; a[ir] = 0.574 * x[ir] ** 1.61; b[ir] = -0.527 * x[ir] ** 1.61
    y = x[~ir] - 1.82
    a[~ir] = 1 + 0.17699 * y - 0.50447 * y ** 2 - 0.02427 * y ** 3 + 0.72085 * y ** 4 + 0.01979 * y ** 5 - 0.77530 * y ** 6 + 0.32999 * y ** 7
    b[~ir] = 1.41338 * y + 2.28305 * y ** 2 + 1.07233 * y ** 3 - 5.38434 * y ** 4 - 0.62251 * y ** 5 + 5.30260 * y ** 6 - 2.09002 * y ** 7
    return a + b / rv


def ext_coeffs():
    k = {}
    for f in FILTS:
        w, t = filt_curve("Roman_WFI." + f); k[f] = float(np.trapz(ccm(w) * t, w) / np.trapz(t, w))
    return k


def synth(wl_A, flam, fid, av=0.0):
    """Photon-weighted mean f_nu (erg/s/cm2/Hz for flam in erg/s/cm2/A) through a filter; NaN if the spectrum does not cover it."""
    w, t = filt_curve(fid); good = t > 0.01 * t.max()
    if w[good].min() < wl_A.min() or w[good].max() > wl_A.max(): return np.nan
    f = np.interp(w, wl_A, flam) * 10 ** (-0.4 * av * ccm(w))
    return float(np.trapz(f * t * w, w) / np.trapz(t * C_A / w, w))


def load_standards():
    S = pd.read_csv(os.path.join(TPL, "standards.csv")); out = []
    for r in S.itertuples():
        p = os.path.join(TPL, r.file); p = p if os.path.exists(p) else p + ".gz"
        d = fits.open(p)[0].data; w = d[0] * 1e4; f = d[1]; g = np.isfinite(w) & np.isfinite(f) & (w > 0); o = np.argsort(w[g])
        out.append(dict(spt=r.spt, w=w[g][o], f=f[g][o]))
    return out


def mamajek():
    rows = {}; hdr = None
    for l in open(os.path.join(TPL, "mamajek.txt")):
        if l.startswith("#SpT") and hdr is None: hdr = l.replace("#", "").split()
        elif hdr and len(l.split()) == len(hdr) and l[0] in "MLTKGF" and l.split()[0].endswith("V"):
            v = l.split(); rows[v[0][:-1]] = {h: v[i] for i, h in enumerate(hdr)}
    def num(s):
        try: return float(s)
        except Exception: return np.nan
    return {k: dict(MJ=num(v["M_J"]), MKs=num(v["M_Ks"]), R=num(v["R_Rsun"]), M=num(v["Msun"]), Teff=num(v["Teff"])) for k, v in rows.items()}


def spt_num(s):
    s = s.replace("d/sd", "").replace("esd", "").replace("sd", ""); return {"M": 0, "L": 10, "T": 20}[s[0]] + float(s[1:])


# ------------------------------------------------------------------ A: SED
def sed_table(name):
    E = pd.read_csv(os.path.join(FU, f"forced_{name}_exposures.csv"), dtype={"program": str}); E = E[E.status == "ok"]
    O = pd.read_csv(os.path.join(FU, f"forced_{name}_objects.csv"), dtype={"program": str}).merge(E[["expname", "filt", "njy_per_dn", "ee_exposure", "n_cal", "mjd_mid"]], on="expname")
    O["f"] = O.ap_dn * O.njy_per_dn; O = O[~O.dq_bad & np.isfinite(O.f)]
    rows = []; ee06 = {}
    for (prog, filt), g in O.groupby(["program", "filt"]):
        eg = E[(E.program == prog) & (E.filt == filt)]
        ee_cal = np.nanmedian(eg.ee_exposure[eg.n_cal >= 3]) if (eg.n_cal >= 3).any() else np.nan
        c = g[g.obj.str.startswith("control") & np.isfinite(g.cat_psf_flux)]
        ee_ctl = c.f.sum() / c.cat_psf_flux.sum() if len(c) >= 5 else np.nan
        ee = ee_cal if np.isfinite(ee_cal) else ee_ctl
        if prog == "1006": ee06[filt] = ee
        if not np.isfinite(ee): ee = ee06.get(filt, np.nan)
        for obj, q in g.groupby("obj"):
            n = len(q); sd = rsd(q.f) if n > 2 else (np.std(q.f, ddof=1) if n == 2 else np.nan)
            rows.append(dict(name=name, program=prog, filt=filt, obj=obj, n=n, ee=ee, ee_cal=ee_cal, ee_ctl=ee_ctl, flux_nJy=q.f.mean() / ee, err_nJy=sd / np.sqrt(n) / ee if n > 1 else np.nan,
                             n_cat=int(np.isfinite(q.cat_psf_flux).sum()), cat_psf_nJy=np.nanmedian(q.cat_psf_flux) if np.isfinite(q.cat_psf_flux).any() else np.nan,
                             mjd_min=q.mjd_mid.min(), mjd_max=q.mjd_mid.max()))
    S = pd.DataFrame(rows); S["snr"] = S.flux_nJy / S.err_nJy; S["detected"] = S.snr >= 5
    S["ab_mag"] = np.where(S.detected, ab(S.flux_nJy), np.nan); S["ab_err"] = np.where(S.detected, 1.0857 / S.snr, np.nan); S["ab_ul3"] = np.where(~S.detected, ab(np.maximum(S.flux_nJy, 0) + 3 * S.err_nJy), np.nan)
    S.to_csv(os.path.join(FU, f"sed_{name}.csv"), index=False)
    return S, O, E


# ------------------------------------------------------------------ B: fits
def field_templates(name, E):
    A = pd.read_parquet(os.path.join(FU, f"forced_{name}_astrom.parquet")).merge(E[E.program == "1006"][["expname", "filt"]], on="expname")
    g = A.groupby(["sid", "filt"]).flux.agg(["median", "count", rsd]).reset_index()
    nexp = A.groupby("filt").expname.nunique()
    g["frac"] = g["count"] / g.filt.map(nexp); g["err"] = g["rsd"] / np.sqrt(g["count"])
    F = g.pivot(index="sid", columns="filt", values="median"); Er = g.pivot(index="sid", columns="filt", values="err"); Fr = g.pivot(index="sid", columns="filt", values="frac")
    ok = (Fr[FILTS] > 0.5).all(axis=1) & np.isfinite(F[FILTS]).all(axis=1) & np.isfinite(Er[FILTS]).all(axis=1)
    return F.loc[ok, FILTS], Er.loc[ok, FILTS]


def fit_lmc(obs, err, TF, TE, kext, exclude_sid):
    best = None; avs = np.arange(0, 20.01, 0.05); dls = np.arange(-0.45, 0.451, 0.03); kv = np.array([kext[f] for f in FILTS])
    att = 10 ** (-0.4 * avs[:, None] * kv[None, :])                                   # (nav, 8)
    sc = 10 ** (-0.4 * dls)
    rows = []
    for sid in TF.index:
        if sid == exclude_sid: continue
        t = TF.loc[sid].values; te = TE.loc[sid].values
        m = t[None, None, :] * att[:, None, :] * sc[None, :, None]                    # (nav, ndl, 8)
        s2 = err[None, None, :] ** 2 + (0.05 * m) ** 2 + (te[None, None, :] * att[:, None, :] * sc[None, :, None]) ** 2
        c2 = ((obs[None, None, :] - m) ** 2 / s2).sum(axis=2) + (dls[None, :] / 0.15) ** 2
        i, j = np.unravel_index(np.argmin(c2), c2.shape)
        rows.append(dict(model="LMC star", template=int(sid), av=float(avs[i]), dmag=float(dls[j]), chi2=float(c2[i, j]), ndof=8 - 2 + 1, tmag_f146=float(ab(t[4]))))
    return pd.DataFrame(rows).sort_values("chi2")


def fit_dwarfs(obs, err, stds, avmax, label):
    rows = []; fl = FILTS[1:]; o = obs[1:]; e = err[1:]
    for s in stds:
        for av in np.arange(0, avmax + 1e-9, 0.05):
            m = np.array([synth(s["w"], s["f"], "Roman_WFI." + f, av) for f in fl])
            if not np.isfinite(m).all(): continue
            s2 = e ** 2 + (0.05 * np.maximum(o, 0)) ** 2
            a = (m * o / s2).sum() / (m * m / s2).sum(); c2 = ((o - a * m) ** 2 / s2).sum()
            rows.append(dict(model=label, template=s["spt"], av=float(av), scale=float(a), chi2=float(c2), ndof=len(fl) - 2))
    R = pd.DataFrame(rows)
    return R.loc[R.groupby("template").chi2.idxmin()].sort_values("chi2") if len(R) else R


def dwarf_distance(s, scale, av, MJ):
    """Distance (pc) from the 2MASS J magnitude of the scaled template and M_J of the type."""
    w, t = filt_curve("2MASS_2MASS.J"); f = np.interp(w, s["w"], s["f"]) * scale
    flam = np.trapz(f * t * w, w) / np.trapz(t * w, w); J = -2.5 * np.log10(flam / 3.129e-10)
    return J, 10 ** ((J - MJ + 5) / 5)


# ------------------------------------------------------------------ C: point-like
def pointlike(name, rng):
    Sr = Series(name, 1); st = Sr.stars(); tm = float(st.loc[st.row == Sr.row, "mag"].iloc[0])
    yy, xx = np.mgrid[0:Sr.S, 0:Sr.S]
    def conc(px, py, data, every=3):
        out = []
        for i in np.where(Sr.ok)[0][::every]:
            ix, iy = int(round(px[i])), int(round(py[i]))
            if ix < 12 or iy < 12 or ix > Sr.S - 13 or iy > Sr.S - 13: continue
            sub = data[i][iy - 11:iy + 12, ix - 11:ix + 12].astype(float); bad = (Sr.dq[i][iy - 3:iy + 4, ix - 3:ix + 4] & BADDQ) > 0
            if bad.any() or not np.isfinite(sub[8:15, 8:15]).all(): continue
            rr = np.hypot(xx[iy - 11:iy + 12, ix - 11:ix + 12] - px[i], yy[iy - 11:iy + 12, ix - 11:ix + 12] - py[i])
            bk = np.nanmedian(sub[(rr > 6) & (rr < 10)]); w1 = ap_weights(23, 11 + px[i] - ix, 11 + py[i] - iy, 1.0); w3 = ap_weights(23, 11 + px[i] - ix, 11 + py[i] - iy, 3.0)
            out.append((((sub - bk) * w1).sum(), ((sub - bk) * w3).sum()))
        out = np.array(out)
        return (np.sum(out[:, 0]) / np.sum(out[:, 1]), len(out)) if len(out) > 20 else (np.nan, len(out))
    rows = []
    c, n = conc(Sr.tx, Sr.ty, Sr.norm); rows.append(dict(obj="target", sid=int(st.loc[st.row == Sr.row, "sid"].iloc[0]), mag=tm, conc=c, n=n))
    for width in (0.5, 1.0, 1.5):
        cs = st[((st.mag - tm).abs() <= width) & (st.nn >= 0.6) & (np.maximum(st.dx.abs(), st.dy.abs()) < Sr.c0 - 16) & (st.row != Sr.row)]
        if len(cs) >= 6: break
    for _, s in cs.iterrows():
        x, y = Sr.star_xy(int(s.row)); c, n = conc(x, y, Sr.norm); rows.append(dict(obj="comparison", sid=int(s.sid), mag=s.mag, conc=c, n=n))
    # synthetic compact galaxy and synthetic point source of the target's flux at a blank position
    stamp = Sr.bright_stamp(exclude_xy=[(0, 0)])
    if stamp is not None:
        from scipy.ndimage import gaussian_filter
        fl = np.full(Sr.n, 3631e9 * 10 ** (-0.4 * tm)); blank = None
        for _ in range(4000):
            p = rng.uniform(-Sr.c0 + 20, Sr.c0 - 20, 2)
            if len(st) and np.hypot(st.dx - p[0], st.dy - p[1]).min() > 9: blank = p; break
        if blank is not None:
            qx = Sr.tx + blank[0]; qy = Sr.ty + blank[1]
            for lab, sg in (("synthetic point source", 0.0), ("synthetic galaxy FWHM 0.10 arcsec", 0.10 / PIX / 2.355), ("synthetic galaxy FWHM 0.15 arcsec", 0.15 / PIX / 2.355), ("synthetic galaxy FWHM 0.25 arcsec", 0.25 / PIX / 2.355)):
                s2 = dict(stamp); s2["stamps"] = np.array([gaussian_filter(z, sg) for z in stamp["stamps"]]) if sg > 0 else stamp["stamps"]
                c, n = conc(qx, qy, Sr.inject(Sr.norm, s2, qx, qy, fl)); rows.append(dict(obj=lab, sid=-1, mag=tm, conc=c, n=n))
    P = pd.DataFrame(rows); cmp_ = P[P.obj == "comparison"].conc.dropna(); med = cmp_.median(); sg = rsd(cmp_)
    P["dev_sigma"] = (P.conc - med) / sg; P["point_like"] = P.dev_sigma.abs() <= 3
    P.to_csv(os.path.join(FU, f"pointlike_{name}.csv"), index=False)
    return P, dict(comparison_median=float(med), comparison_sigma=float(sg), n_comparison=int(len(cmp_)), mag_halfwidth=width)


# ------------------------------------------------------------------ D: motion
def motion(name, T, E_all):
    A = pd.read_parquet(os.path.join(FU, f"forced_{name}_astrom.parquet"))
    E = pd.read_csv(os.path.join(FU, f"forced_{name}_exposures.csv"), dtype={"program": str}); E = E[E.status.str.startswith("ok")]
    A = A.merge(E[["expname", "program", "filt", "mjd_mid"]], on="expname")
    st = pd.read_parquet(os.path.join(SEARCH, f"{T['det']}_d1_stars.parquet")); c = np.cos(np.radians(T["dec"]))
    st = st.assign(xi=(st.ra - T["ra"]) * c * 3600, eta=(st.dec - T["dec"]) * 3600).set_index("sid")
    A["xi0"] = A.sid.map(st.xi); A["eta0"] = A.sid.map(st.eta); A["mag"] = A.sid.map(st.mag)
    tmag = float(st.loc[T["sid"], "mag"])
    cand = st[(np.hypot(st.xi, st.eta) < 20) & ((st.mag - tmag).abs() <= 0.6) & (st.nn >= 0.5)].index.tolist()
    if T["sid"] not in cand: cand.append(T["sid"])
    # local frame: per exposure, median residual of the stars within 8 arcsec of each object (excluding it), F146 < 22.5
    recs = []
    for exp, g in A.groupby("expname"):
        gx, gy, gm, gs = g.xi0.values, g.eta0.values, g.mag.values, g.sid.values
        for sid in cand:
            k = np.where(gs == sid)[0]
            if not len(k): continue
            k = k[0]; d = np.hypot(gx - gx[k], gy - gy[k]); nb = (d < 8) & (d > 0.3) & (gm < 22.5)
            if nb.sum() < 10: continue
            recs.append((exp, sid, g.dxi_mas.values[k] - np.median(g.dxi_mas.values[nb]), g.deta_mas.values[k] - np.median(g.deta_mas.values[nb]), int(nb.sum())))
    L = pd.DataFrame(recs, columns=["expname", "sid", "dxi", "deta", "n_local"]).merge(E[["expname", "program", "filt", "mjd_mid"]], on="expname")
    L["epoch"] = L.program + "_" + np.floor(L.mjd_mid).astype(int).astype(str)
    tt = Time(L.mjd_mid.values, format="mjd"); eb = get_body_barycentric("earth", tt); X = eb.x.to_value("au"); Y = eb.y.to_value("au"); Z = eb.z.to_value("au")
    a0, d0 = np.radians(T["ra"]), np.radians(T["dec"])
    L["pf_xi"] = X * np.sin(a0) - Y * np.cos(a0); L["pf_eta"] = X * np.cos(a0) * np.sin(d0) + Y * np.sin(a0) * np.sin(d0) - Z * np.cos(d0)
    tref = L.mjd_mid.median(); L["yr"] = (L.mjd_mid - tref) / 365.25
    def fit(q, filt_offsets, parallax):
        """Weighted LSQ of both coordinates: zero points (per filter if filt_offsets), proper motion, optional parallax."""
        if len(q) < 8: return None
        fl = sorted(q.filt.unique()) if filt_offsets else ["all"]
        nf = len(fl); col = (q.filt.map({f: i for i, f in enumerate(fl)}).values if filt_offsets else np.zeros(len(q), int)); n = len(q)
        sx = q.groupby("epoch").dxi.transform(lambda v: rsd(v) if len(v) > 3 else np.nan).fillna(2.5).clip(lower=0.5).values
        sy = q.groupby("epoch").deta.transform(lambda v: rsd(v) if len(v) > 3 else np.nan).fillna(2.5).clip(lower=0.5).values
        npar = 2 * nf + 2 + (1 if parallax else 0); M = np.zeros((2 * n, npar)); y = np.r_[q.dxi.values, q.deta.values]; w = np.r_[1 / sx, 1 / sy]
        M[np.arange(n), col] = 1; M[n + np.arange(n), nf + col] = 1; M[:n, 2 * nf] = q.yr.values; M[n:, 2 * nf + 1] = q.yr.values
        if parallax: M[:n, 2 * nf + 2] = q.pf_xi.values; M[n:, 2 * nf + 2] = q.pf_eta.values
        try:
            cov = np.linalg.inv((M * w[:, None]).T @ (M * w[:, None])); p = cov @ (M * w[:, None]).T @ (y * w)
        except Exception:
            return None
        out = dict(pm_xi=p[2 * nf], pm_eta=p[2 * nf + 1], e_pm_xi=np.sqrt(cov[2 * nf, 2 * nf]), e_pm_eta=np.sqrt(cov[2 * nf + 1, 2 * nf + 1]), n=n, n_epochs=q.epoch.nunique())
        if parallax: out.update(plx=p[2 * nf + 2], e_plx=np.sqrt(cov[2 * nf + 2, 2 * nf + 2]))
        return out
    fits_ = []
    for sid in cand:
        q = L[L.sid == sid]
        for lab, qq, fo in (("F146 only", q[q.filt == "F146"], False), ("all filters, per-filter zero points", q, True)):
            for par in (False, True):
                r = fit(qq, fo, par)
                if r: r.update(sid=sid, is_target=(sid == T["sid"]), subset=lab, parallax_fitted=par, span_days=float(qq.mjd_mid.max() - qq.mjd_mid.min())); fits_.append(r)
    Ft = pd.DataFrame(fits_); Ft.to_csv(os.path.join(FU, f"astrom_{name}_fits.csv"), index=False)
    ep = L[L.sid == T["sid"]].groupby(["epoch", "filt"]).agg(n=("dxi", "size"), mjd=("mjd_mid", "mean"), dxi=("dxi", "median"), deta=("deta", "median"), s_xi=("dxi", rsd), s_eta=("deta", rsd)).reset_index()
    ep.to_csv(os.path.join(FU, f"astrom_{name}_epochs.csv"), index=False)
    out = {}
    for (lab, par), g in Ft.groupby(["subset", "parallax_fitted"]):
        t = g[g.is_target]; cmp_ = g[~g.is_target]
        # comparison stars measured over the same span as the target
        if not len(t): continue
        t = t.iloc[0]; cmp_ = cmp_[(cmp_.n_epochs >= t.n_epochs - 1) & (cmp_.span_days >= 0.8 * t.span_days)]
        if len(cmp_) < 5: continue
        d = dict(n_comparison=int(len(cmp_)), span_days=float(t.span_days), n_exposures=int(t.n), n_epochs=int(t.n_epochs))
        for k in ("pm_xi", "pm_eta") + (("plx",) if par else ()):
            s = rsd(cmp_[k]); d[k] = float(t[k]); d["formal_e_" + k] = float(t["e_" + k]); d["empirical_e_" + k] = float(s); d["comparison_median_" + k] = float(cmp_[k].median())
            d["signif_" + k] = float((t[k] - cmp_[k].median()) / s)
        tot = np.hypot(t.pm_xi - cmp_.pm_xi.median(), t.pm_eta - cmp_.pm_eta.median()); ctot = np.hypot(cmp_.pm_xi - cmp_.pm_xi.median(), cmp_.pm_eta - cmp_.pm_eta.median())
        d.update(pm_total=float(tot), pm_total_percentile_among_comparison=float((ctot < tot).mean() * 100), pm_total_comparison_p95=float(np.percentile(ctot, 95)), pm_total_comparison_p997=float(np.percentile(ctot, 99.7)) if len(ctot) >= 30 else None)
        out[f"{lab}; parallax {'fitted' if par else 'not fitted'}"] = d
    return out, ep


if __name__ == "__main__":
    ap_ = argparse.ArgumentParser(); ap_.add_argument("--names", default="c46793,c8186,c11128"); a = ap_.parse_args()
    kext = ext_coeffs(); stds = load_standards(); MM = mamajek(); rng = np.random.default_rng(17)
    print("A_band/A_V:", {k: round(v, 3) for k, v in kext.items()}, flush=True)
    for name in a.names.split(","):
        T = RULES["targets"][name]; S, O, E = sed_table(name); J = dict(name=name, extinction_coefficients=kext)
        t6 = S[(S.program == "1006") & (S.obj == "target")].set_index("filt").reindex(FILTS)
        print(f"== {name}\n", t6[["n", "ee", "flux_nJy", "err_nJy", "snr", "detected", "ab_mag", "ab_err", "ab_ul3", "n_cat"]].round(3).to_string(), flush=True)
        # validation: controls forced/catalogue, empties S/N
        c6 = S[(S.program == "1006") & S.obj.str.startswith("control") & (S.n_cat > 0.5 * S.n)]; e6 = S[(S.program == "1006") & S.obj.str.startswith("empty")]
        J["validation"] = dict(control_forced_over_catalogue_median=float((c6.flux_nJy / c6.cat_psf_nJy).median()), control_forced_over_catalogue_rsd=float(rsd(c6.flux_nJy / c6.cat_psf_nJy)), n_control_measurements=int(len(c6)),
                               empty_fraction_detected_5sigma=float(e6.detected.mean()), empty_flux_median_nJy=float(e6.flux_nJy.median()), empty_flux_rsd_nJy=float(rsd(e6.flux_nJy)),
                               note="empty positions are >= 0.5-0.8 arcsec from every star of the 1018 F146 catalogue; flux found there is uncatalogued faint stars (confusion), not measurement error")
        obs = t6.flux_nJy.values.astype(float); err = t6.err_nJy.values.astype(float)
        J["sed_1006"] = {f: dict(flux_nJy=float(obs[i]), err_nJy=float(err[i]), detected=bool(t6.detected.values[i]), ab=None if not t6.detected.values[i] else float(t6.ab_mag.values[i]),
                                 ab_ul3=None if t6.detected.values[i] else float(t6.ab_ul3.values[i])) for i, f in enumerate(FILTS)}
        fitrows = []
        if np.isfinite(obs).all() and np.isfinite(err).all():
            TF, TE = field_templates(name, E); L = fit_lmc(obs, err, TF, TE, kext, T["sid"]); L["red_chi2"] = L.chi2 / L.ndof
            D1 = fit_dwarfs(obs, err, stds, 0.3, "dwarf template, A_V <= 0.3"); D2 = fit_dwarfs(obs, err, stds, 5.0, "dwarf template, A_V <= 5")
            for D in (D1, D2): D["red_chi2"] = D.chi2 / D.ndof
            # the dwarf fits do not use F062 (not covered by the spectra): put all models on the same 7 bands for the comparison
            L7 = fit_lmc(np.r_[obs[0], obs[1:]], np.r_[1e12, err[1:]], TF, TE, kext, T["sid"]); L7["model"] = "LMC star (7 bands, F062 ignored)"; L7["ndof"] = 7 - 2 + 1; L7["red_chi2"] = L7.chi2 / L7.ndof
            best7 = min(D1.chi2.min(), D2.chi2.min(), L7.chi2.min())
            def verdict(c2, red): return "EXCLUDED" if (c2 - best7 >= 25 and red > 3) else "allowed"
            for D in (L.head(5), L7.head(5), D1.head(8), D2.head(8)): fitrows.append(D)
            Fa = pd.concat(fitrows, ignore_index=True); Fa.to_csv(os.path.join(FU, f"sedfit_{name}.csv"), index=False)
            b1 = D1.iloc[0]; b2 = D2.iloc[0]; bl = L.iloc[0]; bl7 = L7.iloc[0]
            J["fit_lmc_star"] = dict(n_templates=int(len(L)), template_f146_range=[float(L.tmag_f146.min()), float(L.tmag_f146.max())], best_template_sid=int(bl.template), best_template_f146=float(bl.tmag_f146), A_V=float(bl.av),
                                     dmag=float(bl.dmag), chi2_8band=float(bl.chi2), ndof=int(bl.ndof), red_chi2=float(bl.red_chi2), chi2_7band=float(bl7.chi2), A_V_7band=float(bl7.av),
                                     verdict=verdict(bl7.chi2, bl7.chi2 / bl7.ndof))
            def dsum(D, b):
                acc = D[D.chi2 - D.chi2.min() < 9]; dw = acc[~acc.template.str.contains("sd")]
                d = dict(best=b.template, A_V=float(b.av), chi2=float(b.chi2), ndof=int(b.ndof), red_chi2=float(b.red_chi2), types_within_dchi2_9=sorted(acc.template.tolist(), key=spt_num), verdict=verdict(b.chi2, b.red_chi2))
                key = b.template if b.template[0] in "MLT" else None; s = next(x for x in stds if x["spt"] == b.template)
                # distances for the dwarf-class templates within delta chi2 < 9
                dist = []
                for _, r in dw.iterrows():
                    k = r.template.replace(".0", "").replace(".5", ".5"); mk = MM.get(k)
                    if not mk or not np.isfinite(mk["MJ"]): continue
                    ss = next(x for x in stds if x["spt"] == r.template); Jm, dpc = dwarf_distance(ss, r.scale * 1e-32, r.av, mk["MJ"])
                    dist.append(dict(spt=r.template, dchi2=float(r.chi2 - D.chi2.min()), J_vega=float(Jm), M_J=mk["MJ"], distance_pc=float(dpc), radius_rsun=mk["R"], mass_msun=mk["M"], teff=mk["Teff"],
                                     M_J_if_at_LMC=float(Jm - 18.5), mag_brighter_than_dwarf_if_at_LMC=float(mk["MJ"] - (Jm - 18.5))))
                d["dwarf_class_distances"] = dist
                return d
            J["fit_dwarf_foreground"] = dsum(D1, b1); J["fit_dwarf_free_extinction"] = dsum(D2, b2)
            print("  LMC star: best", J["fit_lmc_star"], "\n  dwarf (A_V<=0.3):", {k: v for k, v in J["fit_dwarf_foreground"].items() if k != "dwarf_class_distances"},
                  "\n   distances:", [(d["spt"], round(d["dchi2"], 1), round(d["distance_pc"]), d["radius_rsun"]) for d in J["fit_dwarf_foreground"]["dwarf_class_distances"]],
                  "\n  dwarf (A_V<=5):", {k: v for k, v in J["fit_dwarf_free_extinction"].items() if k != "dwarf_class_distances"}, flush=True)
            # figure
            import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
            lam = np.array([0.62, 0.87, 1.06, 1.29, 1.46, 1.58, 1.84, 2.13]); fig, ax = plt.subplots(1, 2, figsize=(13, 4.8))
            det = t6.detected.values; ax[0].errorbar(lam[det], obs[det], yerr=np.hypot(err[det], 0.05 * obs[det]), fmt="ko", label="forced photometry (program 1006)", zorder=5)
            ax[0].plot(lam[~det], np.maximum(obs[~det], 0) + 3 * err[~det], "kv", label="3 sigma upper limit", zorder=5)
            kv = np.array([kext[f] for f in FILTS]); ml = TF.loc[bl.template].values * 10 ** (-0.4 * bl.av * kv) * 10 ** (-0.4 * bl.dmag)
            ax[0].plot(lam, ml, "s--", color="C0", mfc="none", label=f"best reddened LMC field star (A_V = {bl.av:.1f}, chi2 = {bl.chi2:.0f})")
            for b, col, lab in ((b1, "C3", "A_V <= 0.3"), (b2, "C1", "A_V <= 5")):
                s = next(x for x in stds if x["spt"] == b.template); m = np.array([synth(s["w"], s["f"], "Roman_WFI." + f, b.av) for f in FILTS]) * b.scale
                ax[0].plot(lam, m, "^-", color=col, mfc="none", label=f"{b.template} template, {lab} (A_V = {b.av:.2f}, chi2 = {b.chi2:.0f})")
            ax[0].set_yscale("log"); ax[0].set_ylim(max(3.0, 0.3 * np.nanmin(np.where(det, obs, np.maximum(obs, 0) + 3 * err))), 3 * np.nanmax(obs)); ax[0].set_xlabel("wavelength (micron)"); ax[0].set_ylabel("flux density (nJy)"); ax[0].legend(fontsize=7); ax[0].set_title(f"{name}: SED and fits")
            for D, col, lab in ((D1, "C3", "A_V <= 0.3"), (D2, "C1", "A_V <= 5")):
                dd = D[~D.template.str.contains("sd")]; ax[1].plot([spt_num(x) for x in dd.template], dd.chi2, "o", color=col, label="dwarf standards, " + lab)
                dd = D[D.template.str.contains("sd")]; ax[1].plot([spt_num(x) for x in dd.template], dd.chi2, "x", color=col, label="subdwarf standards, " + lab)
            ax[1].axhline(bl7.chi2, color="C0", ls="--", label="best reddened LMC star (same 7 bands)"); ax[1].set_yscale("log"); ax[1].set_xlabel("spectral type (0 = M0, 10 = L0, 20 = T0)"); ax[1].set_ylabel("chi2 (7 bands)"); ax[1].legend(fontsize=7)
            fig.tight_layout(); fig.savefig(os.path.join(FU, f"sed_{name}.png"), dpi=120); plt.close(fig)
        P, pj = pointlike(name, rng); J["point_like"] = dict(pj, target_conc=float(P.conc.iloc[0]), target_dev_sigma=float(P.dev_sigma.iloc[0]), target_point_like=bool(P.point_like.iloc[0]),
                                                             synthetic={r.obj: dict(conc=float(r.conc), dev_sigma=float(r.dev_sigma), point_like=bool(r.point_like)) for r in P[P.obj.str.startswith("synthetic")].itertuples()})
        print("  point-like:", J["point_like"], flush=True)
        mo, ep = motion(name, T, E); J["motion_mas_per_yr"] = mo
        print("  motion epochs:\n", ep.round(2).to_string()); print("  motion:", json.dumps(mo, indent=1, default=float)[:3000], flush=True)
        json.dump(J, open(os.path.join(FU, f"sed_{name}.json"), "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
