#!/usr/bin/env python
"""Follow-up step 13 (task 1): is the event a faint moving object crossing the star?

Runs the tests declared in followup_rules.json (T1_mover: a, a2, a3, b, c, d) on the target, on control
stars of similar magnitude in the same cutout (null), and on the same control stars with (i) a synthetic
moving point source and (ii) a synthetic stationary brightening injected into the pixels.

Outputs (work/lmc/followup/): mover_{name}_tests.csv (one row per object and test), mover_{name}_bins.csv
(centroid per time bin), mover_{name}_apertures.csv (binned aperture light curves), mover_{name}_peaks.csv
(>= 5 sigma peaks of the hourly stacks), mover_{name}.json (verdict), mover_{name}.png, hourly_{name}.npz.
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(v, "1")
import sys, json, argparse, warnings
import numpy as np, pandas as pd
warnings.simplefilter("ignore")
sys.path.insert(0, os.path.dirname(__file__))
from fu_pix import *
from scipy.optimize import least_squares
from scipy import ndimage

RES = os.path.join(WORK, "results")
R_AP = np.array([0.1, 0.2, 0.4, 0.8]) / PIX
NBOOT = 200
THETA = np.radians(30.0)


def event_of(name):
    T = RULES["targets"][name]
    c = pd.read_csv(os.path.join(RES, "vet_list_cand.csv")); e = c[(c.det == T["det"]) & (c.date == T["date"]) & (c.sid == T["sid"])].iloc[0]
    return e


def gg(t, a, t0, w, p, c):
    return c + a * np.exp(-np.abs((t - t0) / w) ** p)


def fit_gg(t, y, t0, fwhm, rng=None, nboot=0):
    g = np.isfinite(y)
    t, y = t[g], y[g]
    p0 = [np.nanmax(y[np.abs(t - t0) < fwhm]) if (np.abs(t - t0) < fwhm).any() else 1.0, t0, fwhm / 1.6, 2.0, np.median(y)]
    lo = [-np.inf, t0 - 2 * fwhm, 0.05 * fwhm, 1.5, -np.inf]; hi = [np.inf, t0 + 2 * fwhm, 8 * fwhm, 10.0, np.inf]

    def one(yy):
        best = None
        for pp in (2.0, 4.0):
            q = list(p0); q[3] = pp
            try: r = least_squares(lambda p: gg(t, *p) - yy, q, bounds=(lo, hi), max_nfev=200)
            except Exception: continue
            if best is None or r.cost < best.cost: best = r
        return best
    r = one(y)
    if r is None: return dict(fwhm=np.nan, e_fwhm=np.nan, amp=np.nan, p=np.nan)
    f = lambda p: 2 * p[2] * np.log(2) ** (1 / p[3])
    out = dict(fwhm=float(f(r.x)), amp=float(r.x[0]), p=float(r.x[3]), t0=float(r.x[1]))
    if nboot:
        res = y - gg(t, *r.x); fs = []
        for _ in range(nboot):
            rb = one(gg(t, *r.x) + rng.choice(res, len(res)))
            if rb is not None: fs.append(f(rb.x))
        out["e_fwhm"] = float(1.4826 * np.median(np.abs(np.array(fs) - np.median(fs)))) if len(fs) > 10 else np.nan
        out["boot"] = np.array(fs)
    return out


def line_drift(tc, cx, cy, ex, ey, W):
    """Weighted straight-line fits x(t), y(t) through bin centroids; returns D (pixels), sigma_D, slopes."""
    g = np.isfinite(cx) & np.isfinite(cy) & np.isfinite(ex) & np.isfinite(ey) & (ex > 0) & (ey > 0)
    if g.sum() < 4: return np.nan, np.nan, np.nan, np.nan
    out = []
    for c, e in ((cx, ex), (cy, ey)):
        w = 1 / e[g] ** 2; tt = tc[g] - np.average(tc[g], weights=w)
        b = (w * tt * c[g]).sum() / (w * tt * tt).sum(); eb = 1 / np.sqrt((w * tt * tt).sum())
        out += [b, eb]
    D = float(np.hypot(out[0], out[2]) * W); sD = float(np.hypot(out[1], out[3]) * W)
    return D, sD, out[0], out[2]


def run_object(Sr, px, py, data, t0, fwhm, shape, sig, label, rng, catrow=None, hourly=True, v_need=None, dF=None):
    W = 1.5 * fwhm; t = Sr.t; edges = np.linspace(t0 - W / 2, t0 + W / 2, 7); tc = 0.5 * (edges[1:] + edges[:-1])
    base = (shape < 0.1) & Sr.ok
    D, fx, fy, info = Sr.difference(base, data, px, py)
    have = np.isfinite(D).reshape(Sr.n, -1).any(axis=1)
    c0 = Sr.c0; res = dict(label=label, W_h=W, n_in_window=int((have & (np.abs(t - t0) <= W / 2)).sum()),
                           frac_constrained_refs=float(np.mean([i[2] for i in info if i is not None])))
    bins = []
    # ---- a: centroid of the difference light per bin
    cx = np.full(6, np.nan); cy = np.full(6, np.nan); ex = np.full(6, np.nan); ey = np.full(6, np.nan); fl = np.full(6, np.nan)
    for b in range(6):
        idx = np.where(have & (t >= edges[b]) & (t < edges[b + 1]))[0]
        if len(idx) < 1: continue
        def cen(ii):
            st = np.nanmean(D[ii], axis=0); x_e = c0 + fx[ii].mean(); y_e = c0 + fy[ii].mean()
            f, x, y = gauss_fit(st, x_e, y_e, sig, half=3)
            return f, x - x_e, y - y_e
        f, x, y = cen(idx); fl[b], cx[b], cy[b] = f, x, y
        bs = np.array([cen(rng.choice(idx, len(idx))) for _ in range(NBOOT if len(idx) > 1 else 0)])
        if len(bs):
            ex[b] = 1.4826 * np.nanmedian(np.abs(bs[:, 1] - np.nanmedian(bs[:, 1]))); ey[b] = 1.4826 * np.nanmedian(np.abs(bs[:, 2] - np.nanmedian(bs[:, 2])))
        if not np.isfinite(ex[b]) or ex[b] <= 0 or len(idx) < 3:        # too few exposures for a bootstrap: photon-noise-like estimate
            noise = 1.4826 * np.nanmedian(np.abs(D[idx] - np.nanmedian(D[idx]))) / np.sqrt(len(idx))
            e = sig * np.sqrt(8 * np.pi) * sig * noise / max(abs(f), 1e-9)
            ex[b] = max(e, ex[b] if np.isfinite(ex[b]) else 0); ey[b] = max(e, ey[b] if np.isfinite(ey[b]) else 0)
        bins.append(dict(label=label, test="a", bin=b, t_h=tc[b], n=len(idx), cx=x, cy=y, ex=ex[b], ey=ey[b], flux_dn=f))
    Dd, sD, bx, by = line_drift(tc, cx, cy, ex, ey, W)
    res.update(a_D_arcsec=Dd * PIX, a_sigma_arcsec=sD * PIX, a_rate_x_pix_h=bx, a_rate_y_pix_h=by)
    # ---- a2: centroid of the star in the direct images, reference-corrected
    cdx = np.full(Sr.n, np.nan); cdy = np.full(Sr.n, np.nan)
    for i in np.where(Sr.ok)[0]:
        im = data[i] - np.nanmedian(data[i])
        f, x, y = gauss_fit(im, px[i], py[i], sig, half=2)
        cdx[i], cdy[i] = x - px[i], y - py[i]
    ccx = np.full(Sr.n, np.nan); ccy = np.full(Sr.n, np.nan)
    for i in range(Sr.n):
        if info[i] is None or not np.isfinite(cdx[i]): continue
        j, w, _ = info[i]
        if np.isfinite(cdx[j]).all(): ccx[i] = cdx[i] - (w * cdx[j]).sum(); ccy[i] = cdy[i] - (w * cdy[j]).sum()
    sc = 1.4826 * np.nanmedian(np.abs(ccx[base] - np.nanmedian(ccx[base]))), 1.4826 * np.nanmedian(np.abs(ccy[base] - np.nanmedian(ccy[base])))
    c2 = np.full((6, 4), np.nan)
    for b in range(6):
        idx = np.where(np.isfinite(ccx) & (t >= edges[b]) & (t < edges[b + 1]))[0]
        if len(idx) < 1: continue
        c2[b] = ccx[idx].mean(), ccy[idx].mean(), sc[0] / np.sqrt(len(idx)), sc[1] / np.sqrt(len(idx))
        bins.append(dict(label=label, test="a2", bin=b, t_h=tc[b], n=len(idx), cx=c2[b, 0], cy=c2[b, 1], ex=c2[b, 2], ey=c2[b, 3]))
    D2, sD2, bx2, by2 = line_drift(tc, c2[:, 0], c2[:, 1], c2[:, 2], c2[:, 3], W)
    res.update(a2_D_arcsec=D2 * PIX, a2_sigma_arcsec=sD2 * PIX, a2_single_exposure_sigma_pix=float(np.hypot(*sc)))
    # ---- a3: catalogue PSF-fit position (not available for injected objects)
    if catrow is not None:
        qx = np.array(Sr.set["dx"][catrow], "f8"); qy = np.array(Sr.set["dy"][catrow], "f8")
        kx = np.full(Sr.n, np.nan); ky = np.full(Sr.n, np.nan)
        for i in range(Sr.n):
            if info[i] is None or not np.isfinite(qx[i]): continue
            j, w, _ = info[i]
            if np.isfinite(qx[j]).all(): kx[i] = qx[i] - (w * qx[j]).sum(); ky[i] = qy[i] - (w * qy[j]).sum()
        s3 = 1.4826 * np.nanmedian(np.abs(kx[base] - np.nanmedian(kx[base]))), 1.4826 * np.nanmedian(np.abs(ky[base] - np.nanmedian(ky[base])))
        c3 = np.full((6, 4), np.nan)
        for b in range(6):
            idx = np.where(np.isfinite(kx) & (t >= edges[b]) & (t < edges[b + 1]))[0]
            if len(idx) < 1: continue
            c3[b] = kx[idx].mean(), ky[idx].mean(), s3[0] / np.sqrt(len(idx)), s3[1] / np.sqrt(len(idx))
            bins.append(dict(label=label, test="a3", bin=b, t_h=tc[b], n=len(idx), cx=c3[b, 0], cy=c3[b, 1], ex=c3[b, 2], ey=c3[b, 3]))
        D3, sD3, _, _ = line_drift(tc, c3[:, 0], c3[:, 1], c3[:, 2], c3[:, 3], W)
        res.update(a3_D_arcsec=D3 * PIX, a3_sigma_arcsec=sD3 * PIX)
    # ---- b: event duration versus aperture radius
    yy, xx = np.mgrid[0:Sr.S, 0:Sr.S]; rr0 = np.hypot(xx - c0, yy - c0); ann = (rr0 > 9) & (rr0 < 13)
    ap = np.full((len(R_AP), Sr.n), np.nan)
    for i in np.where(have)[0]:
        bk = np.nanmedian(D[i][ann]) if np.isfinite(D[i][ann]).sum() > 50 else 0.0
        for k, r in enumerate(R_AP):
            w = ap_weights(Sr.S, c0 + fx[i], c0 + fy[i], r, sub=3)
            v = (D[i] - bk) * w; nanw = w[~np.isfinite(D[i])].sum() / w.sum()
            cen3 = D[i][c0 - 1:c0 + 2, c0 - 1:c0 + 2]
            if nanw < 0.05 and np.isfinite(cen3).all(): ap[k, i] = np.nansum(v[w > 0]) * Sr.zp[i]
    fits = [fit_gg(t, ap[k], t0, fwhm, rng, nboot=60) for k in range(len(R_AP))]
    for k, r in enumerate((0.1, 0.2, 0.4, 0.8)):
        res[f"b_fwhm_h_r{r}"] = fits[k]["fwhm"]; res[f"b_efwhm_h_r{r}"] = fits[k].get("e_fwhm", np.nan); res[f"b_amp_nJy_r{r}"] = fits[k]["amp"]; res[f"b_p_r{r}"] = fits[k]["p"]
    def ratio(k, k0):
        a_, b_ = fits[k], fits[k0]
        if "boot" not in a_ or "boot" not in b_ or min(len(a_["boot"]), len(b_["boot"])) < 20: return np.nan, np.nan
        m = min(len(a_["boot"]), len(b_["boot"])); q = a_["boot"][:m] / b_["boot"][:m]
        return a_["fwhm"] / b_["fwhm"], 1.4826 * np.median(np.abs(q - np.median(q)))
    r81, e81 = ratio(3, 0); res.update(b_ratio_08_01=r81, b_eratio_08_01=e81)
    for k, nm in ((0, "01"), (2, "04"), (3, "08")):
        rr_, ee_ = ratio(k, 1); res[f"b_ratio_{nm}_02"] = rr_; res[f"b_eratio_{nm}_02"] = ee_
    if catrow is not None:
        Fc = np.array(Sr.set["psf"][catrow], "f8") / Sr.cm; Fc[~Sr.ok] = np.nan
        fc = fit_gg(t, Fc, t0, fwhm, rng, nboot=60); res.update(b_fwhm_h_catpsf=fc["fwhm"], b_efwhm_h_catpsf=fc.get("e_fwhm", np.nan), b_amp_nJy_catpsf=fc["amp"], b_p_catpsf=fc["p"])
        Fa = np.array(Sr.set["ap02"][catrow], "f8") / Sr.cm; Fa[~Sr.ok] = np.nan
        fa = fit_gg(t, Fa, t0, fwhm, rng, nboot=60); res.update(b_fwhm_h_catap02=fa["fwhm"], b_efwhm_h_catap02=fa.get("e_fwhm", np.nan), b_p_catap02=fa["p"])
    # binned aperture light curves for the figure / table
    nb = max(1, int(round(fwhm / DT_H / 6))); aprows = []
    for k, r in enumerate((0.1, 0.2, 0.4, 0.8)):
        for s in range(0, Sr.n - nb + 1, nb):
            v = ap[k, s:s + nb]
            if np.isfinite(v).sum() >= max(1, nb // 2): aprows.append(dict(label=label, r_arcsec=r, t_h=t[s:s + nb].mean(), dflux_nJy=np.nanmean(v), n=int(np.isfinite(v).sum())))
    # ---- c: hourly stacks, references farther than 4.5 h from the event
    peaks = []; stacks = None
    if hourly:
        far = (np.abs(t - t0) > 4.5) & Sr.ok
        Dh, fxh, fyh, _ = Sr.difference(far, data, px, py)
        g = np.exp(-0.5 * (np.mgrid[-4:5, -4:5] ** 2).sum(axis=0) / sig ** 2); g /= np.sqrt((g ** 2).sum())
        st = Sr.stars(); stacks = np.full((8, Sr.S, Sr.S), np.nan, "f4"); nstack = np.zeros(8, int)
        for b in range(8):
            lo = t0 - 4 + b; idx = np.where(np.isfinite(Dh).reshape(Sr.n, -1).any(axis=1) & (t >= lo) & (t < lo + 1))[0]
            nstack[b] = len(idx)
            if len(idx) < 5: continue
            im = np.nanmean(Dh[idx], axis=0); stacks[b] = im
            z = np.where(np.isfinite(im), im, 0.0); sn = ndimage.correlate(z, g, mode="constant")
            inner = np.zeros_like(im, bool); inner[8:-8, 8:-8] = True
            s0 = 1.4826 * np.median(np.abs(sn[inner] - np.median(sn[inner]))); sn = (sn - np.median(sn[inner])) / s0
            mx = (sn == ndimage.maximum_filter(sn, size=5)) & (sn >= 5) & inner
            for y_, x_ in zip(*np.where(mx)):
                ox = (x_ - (c0 + fxh[idx].mean())); oy = (y_ - (c0 + fyh[idx].mean()))
                dcat = np.hypot(st.dx - (px[0] - Sr.tx[0]) - ox, st.dy - (py[0] - Sr.ty[0]) - oy) if len(st) else np.array([99.0])
                kcat = int(np.argmin(dcat))
                peaks.append(dict(label=label, bin=b, t_mid_h=lo + 0.5 - t0, off_x_arcsec=ox * PIX, off_y_arcsec=oy * PIX, r_arcsec=np.hypot(ox, oy) * PIX, snr=float(sn[y_, x_]),
                                  nearest_cat_arcsec=float(dcat.min() * PIX), nearest_cat_mag=float(st.mag.values[kcat]) if len(st) else np.nan, event_bin=bool(lo < t0 + W / 2 and lo + 1 > t0 - W / 2)))
        P = pd.DataFrame(peaks); mover = False; ntrack = 0
        if len(P):
            q = P[(~P.event_bin) & (P.r_arcsec > 0.25) & (P.nearest_cat_arcsec > 0.2)]
            for a_ in range(len(q)):
                for b_ in range(a_ + 1, len(q)):
                    p1, p2 = q.iloc[a_], q.iloc[b_]
                    if p1.bin == p2.bin: continue
                    vx = (p2.off_x_arcsec - p1.off_x_arcsec) / (p2.t_mid_h - p1.t_mid_h); vy = (p2.off_y_arcsec - p1.off_y_arcsec) / (p2.t_mid_h - p1.t_mid_h)
                    x_at0 = p1.off_x_arcsec - vx * p1.t_mid_h; y_at0 = p1.off_y_arcsec - vy * p1.t_mid_h
                    if np.hypot(x_at0, y_at0) < 0.3: mover = True; ntrack += 1
        res.update(c_n_peaks=len(P), c_n_peaks_counting=int(((~P.event_bin) & (P.r_arcsec > 0.25) & (P.nearest_cat_arcsec > 0.2)).sum()) if len(P) else 0,
                   c_mover_like=bool(mover), c_n_tracks=ntrack, c_min_exposures_per_bin=int(nstack.min()))
        # ---- c2 (addendum): shift-and-stack along straight tracks through the star at t0
        if v_need is not None:
            gk = np.exp(-0.5 * (np.mgrid[-4:5, -4:5] ** 2).sum(axis=0) / sig ** 2); gk /= gk.sum(); nrm = (gk ** 2).sum()
            sel = np.where(np.isfinite(Dh).reshape(Sr.n, -1).any(axis=1) & (np.abs(t - t0) > 0.75 * W) & (np.abs(t - t0) <= 4.0))[0]
            M = np.full((len(sel), Sr.S, Sr.S), np.nan)
            for k, i in enumerate(sel):
                bad = ~np.isfinite(Dh[i]); zz = np.where(bad, 0.0, Dh[i])
                num = ndimage.correlate(zz, gk, mode="constant"); den = ndimage.correlate((~bad).astype(float), gk ** 2, mode="constant")
                M[k] = np.where(den > 0.6 * nrm, num / np.maximum(den, 1e-9), np.nan) * Sr.zp[i]
            tt = t[sel] - t0; kk = np.arange(len(sel)); best = None; best1 = None; ul1 = -np.inf
            for f in (0.5, 0.71, 1.0, 1.41, 2.0):
                for th in np.radians(np.arange(0, 360, 10)):
                    for b in (-0.1 / PIX, 0.0, 0.1 / PIX):
                        x = c0 + fxh[sel] + f * v_need * tt * np.cos(th) - b * np.sin(th); y = c0 + fyh[sel] + f * v_need * tt * np.sin(th) + b * np.cos(th)
                        x0_ = np.floor(x).astype(int); y0_ = np.floor(y).astype(int); ok_ = (x0_ >= 0) & (y0_ >= 0) & (x0_ < Sr.S - 1) & (y0_ < Sr.S - 1)
                        if ok_.sum() < 20: continue
                        k_, xa, ya = kk[ok_], x0_[ok_], y0_[ok_]; wx = x[ok_] - xa; wy = y[ok_] - ya
                        vals = (M[k_, ya, xa] * (1 - wx) * (1 - wy) + M[k_, ya, xa + 1] * wx * (1 - wy) + M[k_, ya + 1, xa] * (1 - wx) * wy + M[k_, ya + 1, xa + 1] * wx * wy)
                        vals = vals[np.isfinite(vals)]
                        if len(vals) < 20: continue
                        F = np.median(vals); sg = 1.2533 * 1.4826 * np.median(np.abs(vals - F)) / np.sqrt(len(vals))
                        rec = dict(F=float(F), sig=float(sg), snr=float(F / sg) if sg > 0 else 0.0, rate_factor=f, pa_deg=float(np.degrees(th)), b_arcsec=b * PIX, n=len(vals))
                        if best is None or rec["snr"] > best["snr"]: best = rec
                        if f == 1.0:
                            ul1 = max(ul1, F + 3 * sg)
                            if best1 is None or rec["snr"] > best1["snr"]: best1 = rec
            if best is not None:
                res.update(c2_max_snr=best["snr"], c2_F_nJy=best["F"], c2_sigma_nJy=best["sig"], c2_rate_factor=best["rate_factor"], c2_pa_deg=best["pa_deg"], c2_b_arcsec=best["b_arcsec"], c2_n=best["n"],
                           c2_needed_rate_max_snr=best1["snr"] if best1 else np.nan, c2_needed_rate_F_nJy=best1["F"] if best1 else np.nan, c2_needed_rate_ul3_nJy=float(ul1),
                           c2_mover_like=bool(dF is not None and best["snr"] >= 5 and best["F"] >= 0.5 * dF))
    return res, bins, aprows, peaks, stacks


def verdicts(r, D_needed):
    out = {}
    for k in ("a", "a2"):
        D, s = r.get(f"{k}_D_arcsec", np.nan), r.get(f"{k}_sigma_arcsec", np.nan)
        if not np.isfinite(D) or not np.isfinite(s): out[k] = "NOT MEASURED"
        elif D >= 0.10 and D >= 3 * s and k == "a": out[k] = "MOVER-LIKE"
        elif D >= 3 * s and k == "a2": out[k] = "MOVER-LIKE"
        elif D < 3 * s: out[k] = "STATIONARY"
        else: out[k] = "INCONCLUSIVE"
    r81, e81 = r.get("b_ratio_08_01", np.nan), r.get("b_eratio_08_01", np.nan)
    if np.isfinite(r81) and np.isfinite(e81) and r81 >= 1.5 and (r81 - 1) >= 3 * e81: out["b"] = "MOVER-LIKE"
    else:
        ok = True
        for nm in ("01", "04", "08"):
            q, e = r.get(f"b_ratio_{nm}_02", np.nan), r.get(f"b_eratio_{nm}_02", np.nan)
            if not (np.isfinite(q) and np.isfinite(e)) or abs(q - 1) > 3 * e or (nm != "01" and q >= 1.25): ok = False
        out["b"] = "SAME-SHAPE" if ok else "INCONCLUSIVE"
    out["c"] = "MOVER-LIKE" if r.get("c_mover_like") else "no track"
    out["c2"] = "NOT MEASURED" if r.get("c2_mover_like") is None else ("MOVER-LIKE" if r.get("c2_mover_like") else "no mover")
    return out


if __name__ == "__main__":
    ap_ = argparse.ArgumentParser(); ap_.add_argument("--names", default="c46793,c8186,c11128"); a = ap_.parse_args()
    for name in a.names.split(","):
        rng = np.random.default_rng(20261211)
        Sr = Series(name, 1); e = event_of(name); ti = np.arange(Sr.n, dtype=float)
        shape = pspl_excess(ti, e.i0, e.tE, e.u0) / (pspl_A(e.u0) - 1)
        t0 = float(np.interp(e.i0, ti, Sr.t)); fwhm = float(2 * e.hwhm * DT_H); W = 1.5 * fwhm
        sig = Sr.psf_sigma(); st = Sr.stars(); tmag = float(e.mag)
        dF = float(e.a * e.sigma * np.nanmedian(np.array(Sr.set["psf"][Sr.row], "f8")))
        print(f"== {name}: {Sr.det}, t0 = {t0:.3f} h, FWHM = {fwhm:.3f} h, W = {W:.3f} h, PSF sigma = {sig:.3f} pix, peak excess = {dF:.0f} nJy, stars in cutout = {len(st)}", flush=True)
        # control stars by the declared rule
        try:
            vf = pd.read_parquet(os.path.join(RES, "variables_flagged.parquet")); vf = set(vf[(vf.det == Sr.det) & (vf.date == 1)].sid.values) if "date" in vf.columns else set(vf[vf.det == Sr.det].sid.values)
        except Exception:
            vf = set()
        cand = st[(np.maximum(st.dx.abs(), st.dy.abs()) < Sr.c0 - 24) & (st.nn >= 0.5) & (np.hypot(st.dx, st.dy) >= 15) & (~st.sid.isin(vf)) & (st.nvalid >= 0.9 * Sr.n)].copy()
        cand["dm"] = (cand.mag - tmag).abs()
        for width in (0.5, 1.0, 1.5, 2.5):          # declared: 0.5, then 1.0; wider only when the cutout holds fewer than 3 such stars (recorded in the json)
            if (cand.dm <= width).sum() >= 3: break
        ctl = cand[cand.dm <= width].sort_values("dm").head(4)
        print("controls:\n", ctl.round(3).to_string(), flush=True)
        stamp = Sr.bright_stamp(exclude_xy=[(0, 0)] + [(c.dx, c.dy) for _, c in ctl.iterrows()])
        # rate of the synthetic mover: FWHM of the 0.1 arcsec aperture response to a passing point source
        ms = np.nanmean(stamp["stamps"], axis=0); h = stamp["half"]; ss = np.linspace(-4, 4, 161)
        gresp = np.array([(ms * ap_weights(2 * h + 1, h + s_, h, R_AP[0], sub=5)).sum() for s_ in ss]); gh = gresp >= 0.5 * gresp.max()
        Ws = float(ss[gh].max() - ss[gh].min()); v = Ws / fwhm; D_needed = v * W * PIX
        print(f"PSF star for injections: sid {stamp['sid']} (F146 {stamp['mag']:.2f}); 0.1 arcsec aperture response FWHM = {Ws:.2f} pix -> rate {v:.2f} pix/h = {v * PIX:.3f} arcsec/h; D_needed = {D_needed:.3f} arcsec", flush=True)
        rows, bins, aprows, peaks = [], [], [], []
        r, b_, a_, p_, stacks = run_object(Sr, Sr.tx, Sr.ty, Sr.norm, t0, fwhm, shape, sig, "target", rng, catrow=Sr.row, v_need=v, dF=dF)
        rows.append(r); bins += b_; aprows += a_; peaks += p_
        np.savez_compressed(os.path.join(FU, f"hourly_{name}.npz"), stacks=stacks, t0=t0, sig=sig)
        for ci, (_, c) in enumerate(ctl.iterrows()):
            cx_, cy_ = Sr.star_xy(int(c.row)); lab = f"control{ci + 1}_sid{int(c.sid)}"
            r, b_, a_, p_, _ = run_object(Sr, cx_, cy_, Sr.norm, t0, fwhm, shape, sig, lab + "_null", rng, catrow=int(c.row), v_need=v, dF=dF); r["mag"] = c.mag
            rows.append(r); bins += b_; aprows += a_; peaks += p_
            for imp in (0.0, 0.1):
                s_ = v * (Sr.t - t0); qx = cx_ + s_ * np.cos(THETA) - (imp / PIX) * np.sin(THETA); qy = cy_ + s_ * np.sin(THETA) + (imp / PIX) * np.cos(THETA)
                inside = (np.abs(qx - Sr.c0) < Sr.c0 - 8) & (np.abs(qy - Sr.c0) < Sr.c0 - 8)
                dat = Sr.inject(Sr.norm, stamp, qx, qy, np.where(inside, dF, 0.0))
                r, b_, a_, p_, stk = run_object(Sr, cx_, cy_, dat, t0, fwhm, shape, sig, lab + f"_mover_b{imp}", rng, v_need=v, dF=dF); r["mag"] = c.mag
                rows.append(r); bins += b_; aprows += a_; peaks += p_
                if ci == 0 and imp == 0.0: np.savez_compressed(os.path.join(FU, f"hourly_{name}_injmover.npz"), stacks=stk, t0=t0, sig=sig)
            dat = Sr.inject(Sr.norm, stamp, cx_, cy_, dF * shape)
            r, b_, a_, p_, _ = run_object(Sr, cx_, cy_, dat, t0, fwhm, shape, sig, lab + "_stationary", rng, v_need=v, dF=dF); r["mag"] = c.mag
            rows.append(r); bins += b_; aprows += a_; peaks += p_
            print("done", lab, flush=True)
        T = pd.DataFrame(rows)
        V = pd.DataFrame([verdicts(r_, D_needed) for r_ in rows]); V.columns = ["verdict_" + c for c in V.columns]
        T = pd.concat([T, V], axis=1); T["D_needed_arcsec"] = D_needed; T["mover_rate_arcsec_h"] = v * PIX
        T.to_csv(os.path.join(FU, f"mover_{name}_tests.csv"), index=False)
        pd.DataFrame(bins).to_csv(os.path.join(FU, f"mover_{name}_bins.csv"), index=False)
        pd.DataFrame(aprows).to_csv(os.path.join(FU, f"mover_{name}_apertures.csv"), index=False)
        pd.DataFrame(peaks).to_csv(os.path.join(FU, f"mover_{name}_peaks.csv"), index=False)
        # overall verdict by the declared rule
        tg = T.iloc[0]; mv = T[T.label.str.contains("_mover_")]; stn = T[T.label.str.endswith("_stationary")]; nul = T[T.label.str.endswith("_null")]
        valid = {}
        for k in ("a", "a2"):
            valid[k] = bool((mv["verdict_" + k] == "MOVER-LIKE").all() and (stn["verdict_" + k] == "STATIONARY").all())
        dec = {}
        # D_needed for a2 is the direct-centroid displacement actually produced by the central synthetic mover (median over controls)
        D_needed_a2 = float(np.nanmedian(mv[mv.label.str.endswith("_mover_b0.0")].a2_D_arcsec)) if len(mv) else np.nan
        for k, need in (("a", D_needed), ("a2", D_needed_a2)):
            lim = tg[f"{k}_D_arcsec"] + 3 * tg[f"{k}_sigma_arcsec"]
            dec[k] = bool(valid[k] and tg["verdict_" + k] == "STATIONARY" and lim < 0.5 * need)
        b_valid = bool((mv.verdict_b == "MOVER-LIKE").all() and (stn.verdict_b != "MOVER-LIKE").all())
        c_valid = bool((mv.verdict_c == "MOVER-LIKE").all() and (stn.verdict_c != "MOVER-LIKE").all() and (nul.verdict_c != "MOVER-LIKE").all())
        disagree = (tg.verdict_a == "MOVER-LIKE") != (tg.verdict_a2 == "MOVER-LIKE")
        c2_valid = bool((mv.verdict_c2 == "MOVER-LIKE").all() and (stn.verdict_c2 == "no mover").all() and (nul.verdict_c2 == "no mover").all())
        # a2 failed validation whenever it flags a null control; its disagreement with a then carries no weight (noted in the json)
        if not valid["a2"]: disagree = False
        if (dec["a"] or dec["a2"]) and tg.verdict_b == "SAME-SHAPE" and c2_valid and tg.verdict_c2 == "no mover": overall_c2 = "EXCLUDED at the needed rate"
        elif (tg.verdict_a == "MOVER-LIKE" or tg.verdict_b == "MOVER-LIKE" or tg.verdict_c2 == "MOVER-LIKE") and not (stn.verdict_b == "MOVER-LIKE").any(): overall_c2 = "SUPPORTED"
        else: overall_c2 = "UNDETERMINED"
        if (dec["a"] or dec["a2"]) and not disagree and tg.verdict_b == "SAME-SHAPE" and tg.verdict_c != "MOVER-LIKE": overall = "EXCLUDED at the needed rate"
        elif (tg.verdict_a == "MOVER-LIKE" or tg.verdict_a2 == "MOVER-LIKE" or tg.verdict_b == "MOVER-LIKE") and not disagree and not (stn.verdict_b == "MOVER-LIKE").any(): overall = "SUPPORTED"
        else: overall = "UNDETERMINED"
        J = dict(name=name, t0_h=t0, fwhm_h=fwhm, W_h=W, psf_sigma_pix=sig, peak_excess_nJy=dF, mover_rate_arcsec_h=v * PIX, D_needed_arcsec=D_needed, D_needed_a2_arcsec=D_needed_a2,
                 target={k: (None if isinstance(x, float) and not np.isfinite(x) else (x.item() if hasattr(x, "item") else x)) for k, x in tg.items()},
                 test_valid=dict(a=valid["a"], a2=valid["a2"], b=b_valid, c=c_valid, c2=c2_valid), decisive=dec, overall_with_c2=overall_c2,
                 control_verdicts={k: T.set_index("label")["verdict_" + k].to_dict() for k in ("a", "a2", "b", "c", "c2")}, a_a2_disagree=bool(disagree),
                 rate_excluded_3sigma_arcsec_h=dict(a=float((tg.a_D_arcsec + 3 * tg.a_sigma_arcsec) / W), a2_centroid_units=float((tg.a2_D_arcsec + 3 * tg.a2_sigma_arcsec) / W)),
                 overall=overall, n_controls=int(len(ctl)), control_mag_halfwidth=width)
        json.dump(J, open(os.path.join(FU, f"mover_{name}.json"), "w"), indent=1, default=str)
        pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60)
        cols = ["label", "a_D_arcsec", "a_sigma_arcsec", "verdict_a", "a2_D_arcsec", "a2_sigma_arcsec", "verdict_a2", "b_fwhm_h_r0.1", "b_fwhm_h_r0.2", "b_fwhm_h_r0.4", "b_fwhm_h_r0.8",
                "b_ratio_08_01", "b_eratio_08_01", "verdict_b", "c_n_peaks_counting", "verdict_c", "c2_max_snr", "c2_F_nJy", "c2_needed_rate_ul3_nJy", "verdict_c2"]
        print(T[[c for c in cols if c in T.columns]].round(3).to_string()); print(json.dumps({k: J[k] for k in ("test_valid", "decisive", "rate_excluded_3sigma_arcsec_h", "overall", "overall_with_c2")}), flush=True)
        # ---------------- figure
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        B = pd.DataFrame(bins); A = pd.DataFrame(aprows); fig = plt.figure(figsize=(16, 13))
        for rowi, (fn, ttl) in enumerate(((f"hourly_{name}.npz", "target"), (f"hourly_{name}_injmover.npz", "control 1 + synthetic mover"))):
            fp = os.path.join(FU, fn)
            if not os.path.exists(fp): continue
            Z = np.load(fp)["stacks"]
            if Z is None or Z.dtype == object: continue
            vm = 4 * 1.4826 * np.nanmedian(np.abs(Z - np.nanmedian(Z)))
            for b in range(8):
                ax = fig.add_subplot(4, 8, rowi * 8 + b + 1); ax.imshow(Z[b], origin="lower", cmap="gray", vmin=-vm, vmax=vm, extent=[-Sr.c0 * PIX, Sr.c0 * PIX, -Sr.c0 * PIX, Sr.c0 * PIX])
                ax.plot([0], [0], "+", color="C1", ms=14, mew=0.6); ax.set_title(f"{ttl}\n{b - 4:+d} to {b - 3:+d} h", fontsize=8); ax.tick_params(labelsize=6)
        ax = fig.add_subplot(4, 2, 5)
        for lab, col, mk in [("target", "k", "o")] + [(l, "C3", "^") for l in B.label.unique() if l.endswith("_mover_b0.0")] + [(l, "C0", "s") for l in B.label.unique() if l.endswith("_stationary")]:
            q = B[(B.label == lab) & (B.test == "a")]
            if len(q): ax.errorbar(q.cx * PIX, q.cy * PIX, xerr=q.ex * PIX, yerr=q.ey * PIX, fmt=mk + "-", color=col, ms=4, lw=0.7, alpha=1 if lab == "target" else 0.5, label=lab if lab == "target" else None)
        ax.set_xlabel("difference-light centroid dx (arcsec; detector x)"); ax.set_ylabel("dy (arcsec)"); ax.set_title("test a: centroid per time bin (black target, red synthetic movers, blue synthetic stationary)", fontsize=9); ax.set_aspect("equal")
        ax = fig.add_subplot(4, 2, 6)
        for lab, col in [("target", "k")] + [(l, "C3") for l in B.label.unique() if l.endswith("_mover_b0.0")][:2]:
            q = B[(B.label == lab) & (B.test == "a")]
            if len(q): ax.errorbar(q.t_h - t0, np.hypot(q.cx - q.cx.mean(), q.cy - q.cy.mean()) * PIX * np.sign((q.cx - q.cx.mean()) * np.cos(THETA) + (q.cy - q.cy.mean()) * np.sin(THETA)), yerr=np.hypot(q.ex, q.ey) * PIX, fmt="o-", color=col, ms=4, lw=0.7)
        ax.set_xlabel("hours from event peak"); ax.set_ylabel("centroid offset along 30 deg (arcsec)"); ax.set_title("centroid versus time", fontsize=9)
        for pi, lab in enumerate(["target"] + [l for l in A.label.unique() if l.endswith("_mover_b0.0")][:1]):
            ax = fig.add_subplot(4, 2, 7 + pi)
            for r_, col in zip((0.1, 0.2, 0.4, 0.8), ("C0", "C2", "C1", "C3")):
                q = A[(A.label == lab) & (A.r_arcsec == r_) & ((A.t_h - t0).abs() < 4)]
                if len(q): ax.plot(q.t_h - t0, q.dflux_nJy, "-", color=col, lw=0.9, label=f"r = {r_} arcsec")
            ax.axhline(0, color="gray", lw=0.5); ax.set_xlabel("hours from event peak"); ax.set_ylabel("difference flux in aperture (nJy)"); ax.set_title(f"test b: {lab}", fontsize=9); ax.legend(fontsize=7)
        fig.suptitle(f"{name}: mover tests (13_fu_mover.py); needed rate {v * PIX:.3f} arcsec/h; cutouts {Sr.S * PIX:.1f} arcsec wide, detector orientation", fontsize=11)
        fig.tight_layout(); fig.savefig(os.path.join(FU, f"mover_{name}.png"), dpi=110); plt.close(fig)
