"""Deeper pixel-level checks of one object (follow-up of 2026-12-11), from the whole stamps kept by
06_forced.py run with FORCED_KEEP=1 FORCED_HALF=135 FORCED_DIR=deep and all eight filters.

 diff    difference images.  Every exposure is resampled (cubic spline) onto a north-up, east-left grid of 0.055 arcsec
         centred on the position predicted for the target by the exposure's gwcs plus the local shift measured on
         bright comparison stars (the target's own centroid is not used), sky-subtracted, and put on the common
         flux scale of the ensemble zero points.  Stacks per date; D = stack(b) - stack(a).
         Centroid = Gaussian-weighted first moment (sigma 0.09 arcsec, radius 0.3 arcsec, 6 iterations).
         Error of the centroid of D: the same measurement on FAKE differences of constant comparison stars,
         stack_b - stack_a / rho with rho the target's flux ratio b/a.  For a constant star this has exactly the shape
         of a real difference (rho P_b - P_a) including PSF mismatch and registration error; stars within a factor
         2.5 of the target's flux at date b are used.
 psf     concentration (0.2 / 0.4 arcsec aperture flux) per exposure against comparison stars of similar flux; second
         moment width on the stacks; data-quality bits inside the 0.2 arcsec aperture; L4 catalogue flags of the
         matching catalogue row; saturation: peak pixel against the faintest saturated-flagged pixel in the stamp.
 exp     per-exposure table with errors from comparison-star scatter, and the 10-12 estimates from F158, F129, F106.
Usage: 24_deep.py <id> <ra> <dec> [pairs, e.g. F213:E2:E5,F213:E2:E3,F184:E3:E5]
Output: work/bulge2/deep/<id>_diff.csv, _diff.png, _neighbours.csv, _psf.csv, _per_exposure.csv, _e4.csv, _stacks.npz"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json, importlib, numpy as np, pandas as pd
from scipy.ndimage import map_coordinates, maximum_filter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
DEEP = os.path.join(WORK, "deep"); S = 0.055; N = 361; CEN = (N - 1) / 2
BITS = {0: "DO_NOT_USE", 1: "SATURATED", 2: "JUMP_DET", 3: "DROPOUT", 4: "GW_AFFECTED", 5: "PERSISTENCE", 6: "AD_FLOOR", 7: "OUTLIER", 10: "DEAD", 11: "HOT", 12: "WARM",
        13: "LOW_QE", 15: "TELEGRAPH", 16: "NONLINEAR", 20: "NO_LIN_CORR", 30: "OTHER_BAD_PIXEL"}


def bitnames(v):
    return "|".join(BITS.get(b, f"bit{b}") for b in range(32) if int(v) >> b & 1) or "none"


class Obj:
    def __init__(self, tid):
        self.tid = tid
        self.z = np.load(os.path.join(DEEP, tid + ".npz"), allow_pickle=True); self.f = np.load(os.path.join(DEEP, tid + "_full.npz"))
        self.X = pd.read_csv(os.path.join(DEEP, tid + "_exp.csv"))
        self.filt = np.array([str(x) for x in self.z["filt"]]); self.ep = np.array([str(x) for x in self.z["ep"]]); self.mjd = np.array(self.z["mjd"], float)
        assert (self.X.filt.values == self.filt).all() and (self.X.ep.values == self.ep).all()
        self.zp = self.X.zp.values; self.dist = self.z["dist"]

    def resample(self, k):
        """North-up east-left image of exposure k (flux per output pixel on the ensemble scale) and star offsets (arcsec E, N)."""
        img = self.f["img"][k].astype(float); J = self.f["jac"][k]; xs = self.f["xs"][k].astype(float); ys = self.f["ys"][k].astype(float)
        img = np.where(np.isfinite(img), img, np.nanmedian(img)) - float(self.f["sky"][k][0])
        ii, jj = np.mgrid[0:N, 0:N]; dE = (CEN - jj) * S; dN = (CEN - ii) * S
        Ji = np.linalg.inv(J); dx = Ji[0, 0] * dE + Ji[0, 1] * dN; dy = Ji[1, 0] * dE + Ji[1, 1] * dN
        out = map_coordinates(img, [ys[0] + dy, xs[0] + dx], order=3, mode="nearest")
        out *= S * S / abs(np.linalg.det(J)) * 10 ** (0.4 * (self.zp[k] if np.isfinite(self.zp[k]) else 0.0))
        off = (J @ np.vstack([xs - xs[0], ys - ys[0]])).T                       # stars: (dE, dN) arcsec
        return out, off

    def stack(self, filt, ep, sel=None):
        kk = [k for k in range(len(self.filt)) if self.filt[k] == filt and self.ep[k] == ep and (sel is None or sel(k))]
        if not kk:
            return None, None, []
        R = [self.resample(k) for k in kk]
        im = np.median([r[0] for r in R], 0) if len(R) >= 3 else np.mean([r[0] for r in R], 0)
        return im, np.mean([r[1] for r in R], 0), kk


def centroid(im, dE0, dN0, sig=0.09, rad=0.30, it=6):
    """Gaussian-weighted centroid near (dE0, dN0) arcsec; returns (dE, dN) and the weighted flux."""
    ii, jj = np.mgrid[0:N, 0:N]; E = (CEN - jj) * S; Nn = (CEN - ii) * S; e, n = dE0, dN0
    for _ in range(it):
        r2 = (E - e) ** 2 + (Nn - n) ** 2; w = np.exp(-0.5 * r2 / sig ** 2) * (r2 <= rad ** 2); s = np.sum(w * im)
        if not np.isfinite(s) or s == 0:
            return np.nan, np.nan, np.nan
        e2 = np.sum(w * im * E) / s; n2 = np.sum(w * im * Nn) / s
        # a Gaussian weight halves the first-moment offset of a Gaussian of equal width: correct by factor 2 per step
        e, n = e + 2 * (e2 - e), n + 2 * (n2 - n)
        if np.hypot(e - dE0, n - dN0) > rad:
            return np.nan, np.nan, np.nan
    return e, n, s


def apflux(im, dE0, dN0, r=0.2):
    ii, jj = np.mgrid[0:N, 0:N]; E = (CEN - jj) * S; Nn = (CEN - ii) * S
    return float(np.sum(im[(E - dE0) ** 2 + (Nn - dN0) ** 2 <= r * r]))


def width(im, e, n, rad=0.33):
    """Second-moment FWHM (arcsec) inside rad of the centroid."""
    ii, jj = np.mgrid[0:N, 0:N]; E = (CEN - jj) * S; Nn = (CEN - ii) * S; m = (E - e) ** 2 + (Nn - n) ** 2 <= rad * rad
    v = np.clip(im[m], 0, None)
    if v.sum() <= 0:
        return np.nan
    return 2.355 * np.sqrt(0.5 * np.sum(v * ((E[m] - e) ** 2 + (Nn[m] - n) ** 2)) / v.sum())


FLUXWIN = float(os.environ.get("DEEP_FLUXWIN", "3"))     # comparison stars for the centroid errors: down to 1/FLUXWIN of the target's flux (bright targets need a wider window)


def diff(o, pairs):
    rows = []; keep = {}; nb_rows = []
    inside = lambda off: (np.abs(off[:, 0]) < CEN * S - 0.6) & (np.abs(off[:, 1]) < CEN * S - 0.6)
    for filt, ea, eb in pairs:
        A, offa, ka = o.stack(filt, ea); B, offb, kb = o.stack(filt, eb)
        if A is None or B is None:
            rows.append(dict(id=o.tid, filt=filt, pair=f"{ea}->{eb}", status="no exposures on one of the dates")); continue
        off = 0.5 * (offa + offb); D = B - A; keep[f"{filt}_{ea}"] = A; keep[f"{filt}_{eb}"] = B; keep[f"D_{filt}_{ea}_{eb}"] = D
        ok = inside(off)
        fa = np.array([apflux(A, *off[i]) if ok[i] else np.nan for i in range(len(off))]); fb = np.array([apflux(B, *off[i]) if ok[i] else np.nan for i in range(len(off))])
        rho = fb[0] / fa[0]
        ca = np.array([centroid(A, *off[i])[:2] if ok[i] else (np.nan, np.nan) for i in range(len(off))]) - off
        cb = np.array([centroid(B, *off[i])[:2] if ok[i] else (np.nan, np.nan) for i in range(len(off))]) - off
        cd = np.array(centroid(D, 0.0, 0.0)[:2])
        # comparison stars: isolated enough (no other master star within 0.6 arcsec), constant, similar flux at date b
        iso = np.array([np.sum(np.hypot(*(off - off[i]).T) < 0.6) == 1 for i in range(len(off))])
        with np.errstate(all="ignore"):
            const = np.abs(-2.5 * np.log10(fb / fa)) < 0.08
            sim = ok & iso & const & (fb > fb[0] / FLUXWIN) & (fb < fb[0] * 3) & (np.arange(len(off)) > 0)
        fake = []
        for i in np.nonzero(sim)[0]:
            # shift-free: the fake difference is centred on the star's own predicted position
            sh = np.roll(np.roll(B - A / rho, int(round(-off[i, 1] / S)) * -1, 0), int(round(-off[i, 0] / S)) * -1, 1)
            rE = off[i, 0] - round(off[i, 0] / S) * S; rN = off[i, 1] - round(off[i, 1] / S) * S       # sub-pixel remainder
            c = centroid(sh, rE, rN)
            if np.isfinite(c[0]):
                fake.append((c[0] - rE, c[1] - rN))
        fake = np.array(fake) if fake else np.zeros((0, 2))
        rs = lambda v: 1.4826 * np.nanmedian(np.abs(v - np.nanmedian(v))) if np.isfinite(v).sum() >= 4 else np.nan
        sgE, sgN = (rs(fake[:, 0]), rs(fake[:, 1])) if len(fake) >= 4 else (np.nan, np.nan)
        mdE, mdN = (np.nanmedian(fake[:, 0]), np.nanmedian(fake[:, 1])) if len(fake) >= 4 else (0.0, 0.0)
        # registration scatter of single-date centroids of the same stars
        sa = (rs(ca[sim, 0]), rs(ca[sim, 1])); sb = (rs(cb[sim, 0]), rs(cb[sim, 1]))
        # every centroid is taken relative to the median of the comparison stars measured the same way, which removes the
        # registration offset common to all stars of a stack (up to 0.04 arcsec between dates)
        ma = np.nanmedian(ca[sim], 0) if sim.sum() >= 4 else np.zeros(2); mb = np.nanmedian(cb[sim], 0) if sim.sum() >= 4 else np.zeros(2)
        ta = ca[0] - ma; tb = cb[0] - mb; td = cd - np.array([mdE, mdN])
        r = dict(id=o.tid, filt=filt, pair=f"{ea}->{eb}", status="ok", n_exp_a=len(ka), n_exp_b=len(kb), flux_ratio_b_over_a=rho, dmag=-2.5 * np.log10(rho), n_comp=int(sim.sum()), n_fake=len(fake),
                 common_offset_a_dE=ma[0], common_offset_a_dN=ma[1], common_offset_b_dE=mb[0], common_offset_b_dN=mb[1], common_offset_diff_dE=mdE, common_offset_diff_dN=mdN,
                 star_a_dE=ta[0], star_a_dN=ta[1], star_b_dE=tb[0], star_b_dN=tb[1], diff_dE=td[0], diff_dN=td[1],
                 sigma_a_dE=sa[0], sigma_a_dN=sa[1], sigma_b_dE=sb[0], sigma_b_dN=sb[1], sigma_diff_dE=sgE, sigma_diff_dN=sgN)
        r["diff_minus_star_a_dE"] = td[0] - ta[0]; r["diff_minus_star_a_dN"] = td[1] - ta[1]
        r["diff_minus_star_a_err_dE"] = float(np.hypot(sgE, sa[0])); r["diff_minus_star_a_err_dN"] = float(np.hypot(sgN, sa[1]))
        r["diff_minus_star_a_arcsec"] = float(np.hypot(td[0] - ta[0], td[1] - ta[1]))
        r["diff_minus_catalogue_position_arcsec"] = float(np.hypot(*td))
        r["fake_radial_p95_arcsec"] = float(np.nanpercentile(np.hypot(fake[:, 0] - mdE, fake[:, 1] - mdN), 95)) if len(fake) >= 8 else np.nan
        r["fake_radial_max_arcsec"] = float(np.nanmax(np.hypot(fake[:, 0] - mdE, fake[:, 1] - mdN))) if len(fake) >= 4 else np.nan
        # neighbours: local maxima of the date-b and date-a stacks within 2 arcsec, and master-list stars
        dpk = apflux(D, cd[0], cd[1], 0.15)
        cand = []
        for im in ((A, B) if filt in ("F213", "F184") else ()):          # neighbours are listed in the infrared stacks only (the target is faint in F062)
            mx = (im == maximum_filter(im, size=5)) & (im > 0.05 * A[int(CEN) - 2:int(CEN) + 3, int(CEN) - 2:int(CEN) + 3].max())
            for i, j in zip(*np.nonzero(mx)):
                e, n = (CEN - j) * S, (CEN - i) * S
                if 0.25 < np.hypot(e, n) < 2.0 and all(np.hypot(e - c[0], n - c[1]) > 0.15 for c in cand):
                    cand.append((e, n))
        for (e, n) in cand:
            c = centroid(A, e, n, rad=0.2); e2, n2 = (c[0], c[1]) if np.isfinite(c[0]) else (e, n)
            f_a = apflux(A, e2, n2, 0.15); f_b = apflux(B, e2, n2, 0.15); t_a = apflux(A, ca[0, 0], ca[0, 1], 0.15)
            nb_rows.append(dict(id=o.tid, filt=filt, pair=f"{ea}->{eb}", nb_dE=e2, nb_dN=n2, nb_dist=float(np.hypot(e2, n2)), nb_flux_over_target_at_a=f_a / t_a,
                                diff_at_nb_over_diff_at_target=apflux(D, e2, n2, 0.15) / dpk, diff_centroid_to_nb_arcsec=float(np.hypot(cd[0] - e2, cd[1] - n2)),
                                in_master_list=bool(np.any(np.hypot(off[1:, 0] - e2, off[1:, 1] - n2) < 0.15))))
        # largest |D| in 0.35-1.5 arcsec relative to the peak, for target and for fakes
        ii, jj = np.mgrid[0:N, 0:N]; rr = np.hypot((CEN - jj) * S, (CEN - ii) * S); ann = (rr > 0.35) & (rr < 1.5)
        r["max_abs_D_annulus_over_peak"] = float(np.max(np.abs(D[ann])) / np.max(D[rr < 0.2]))
        rows.append(r)
    R = pd.DataFrame(rows); R.to_csv(os.path.join(DEEP, o.tid + "_diff.csv"), index=False)
    NB = pd.DataFrame(nb_rows); NB.to_csv(os.path.join(DEEP, o.tid + "_neighbours.csv"), index=False)
    np.savez_compressed(os.path.join(DEEP, o.tid + "_stacks.npz"), **{k: v.astype(np.float32) for k, v in keep.items()})
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 50)
    print(R.round(4).T.to_string())
    if len(NB):
        print(NB[NB.pair == NB.pair.iloc[0]].round(3).to_string(index=False))
    # figure for inspection: a, b, difference for each pair (central 4.4 arcsec)
    try:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        ok = [p for p in pairs if f"D_{p[0]}_{p[1]}_{p[2]}" in keep]
        fig, ax = plt.subplots(len(ok), 3, figsize=(7.5, 2.6 * len(ok)), squeeze=False); h = 40; sl = slice(int(CEN) - h, int(CEN) + h + 1)
        for a, (filt, ea, eb) in zip(ax, ok):
            A = keep[f"{filt}_{ea}"][sl, sl]; B = keep[f"{filt}_{eb}"][sl, sl]; D = keep[f"D_{filt}_{ea}_{eb}"][sl, sl]; vm = np.nanmax(B)
            for q, (im, t) in zip(a, ((A, f"{filt} {EP_DATE[ea][5:]}"), (B, f"{filt} {EP_DATE[eb][5:]}"), (D, "difference"))):
                q.imshow(np.arcsinh(im / (0.02 * vm)), cmap="gray_r", vmin=-np.arcsinh(15), vmax=np.arcsinh(50), origin="upper"); q.set_title(t, fontsize=8); q.set_xticks([]); q.set_yticks([])
        fig.suptitle(f"{o.tid}: north up, east left, {2 * h * S:.1f} arcsec; same stretch in each row", fontsize=8); plt.tight_layout(); plt.savefig(os.path.join(DEEP, o.tid + "_diff.png"), dpi=120); plt.close()
    except Exception as e:
        print("figure failed", repr(e)[:100])
    return R


def psf(o):
    rows = []; F02 = o.z["F02"]; F04 = o.z["F04"]
    for k in range(len(o.filt)):
        dq = o.f["dq"][k]; img = o.f["img"][k].astype(float); xs = o.f["xs"][k]; ys = o.f["ys"][k]
        yy, xx = np.indices(dq.shape); core = np.hypot(xx - xs[0], yy - ys[0]) <= 0.2 / 0.11
        with np.errstate(all="ignore"):
            c = F02[k] / F04[k]; sim = (o.dist > 0.6) & np.isfinite(c) & (F04[k] > F04[k][0] / 3) & (F04[k] < F04[k][0] * 3); sim[0] = False
        med = np.nanmedian(c[sim]) if sim.sum() >= 5 else np.nan; sd = 1.4826 * np.nanmedian(np.abs(c[sim] - med)) if sim.sum() >= 5 else np.nan
        # flagged cores among the similar comparison stars
        nsat = njump = 0
        for i in np.nonzero(sim)[0]:
            m = np.hypot(xx - xs[i], yy - ys[i]) <= 0.2 / 0.11; v = np.bitwise_or.reduce(dq[m]) if m.any() else 0
            nsat += int(v >> 1 & 1); njump += int(v >> 2 & 1)
        sat = (dq >> 1 & 1).astype(bool) & np.isfinite(img)
        ix, iy = int(round(xs[0])), int(round(ys[0])); pk = float(np.nanmax(img[iy - 1:iy + 2, ix - 1:ix + 2]))
        r = dict(id=o.tid, filt=o.filt[k], ep=o.ep[k], exp=o.X.exp[k], det=o.X.det[k], mjd=o.mjd[k], conc_02_04=c[0], comp_median=med, comp_sigma=sd, conc_z=(c[0] - med) / sd if sd and np.isfinite(sd) else np.nan, n_comp=int(sim.sum()),
                 n_flagged_px_core=int((dq[core] != 0).sum()), core_bits=bitnames(np.bitwise_or.reduce(dq[core])) if core.any() else "none",
                 frac_comp_core_saturated=nsat / max(1, sim.sum()), frac_comp_core_jump=njump / max(1, sim.sum()),
                 peak_pixel=pk, faintest_saturated_flagged_pixel_in_stamp=float(np.nanmin(img[sat])) if sat.any() else np.nan,
                 brightest_unflagged_pixel_in_stamp=float(np.nanmax(np.where((dq & 3) == 0, img, np.nan))))
        # L4 catalogue row of this exposure (if the compact catalogue is on disk)
        p = catpath(o.X.exp[k], o.X.det[k], o.filt[k])
        if p:
            cz = np.load(p); cd = np.cos(np.radians(o.z["decs"][0]))
            d = np.hypot((cz["ra_psf"] - o.z["ras"][0]) * cd, cz["dec_psf"] - o.z["decs"][0]) * 3600; j = int(np.nanargmin(d))
            if d[j] < 0.15:
                r.update(cat_sep=float(d[j]), cat_image_flags=int(cz["image_flags"][j]), cat_psf_flags=int(cz["psf_flags"][j]), cat_warning_flags=int(cz["warning_flags"][j]), cat_sharpness=float(cz["sharpness"][j]),
                         cat_roundness1=float(cz["roundness1"][j]), cat_gof_over_flux=float(cz["psf_gof"][j] / cz["psf_flux"][j]), cat_psf_AB=float(abmag(cz["psf_flux"][j])))
                with np.errstate(all="ignore"):
                    s2 = np.isfinite(cz["psf_flux"]) & (np.abs(abmag(cz["psf_flux"]) - r["cat_psf_AB"]) < 0.5) & ((cz["image_flags"] & 2) == 0)
                r.update(cat_sharpness_field_median=float(np.nanmedian(cz["sharpness"][s2])), cat_sharpness_field_sigma=float(1.4826 * np.nanmedian(np.abs(cz["sharpness"][s2] - np.nanmedian(cz["sharpness"][s2])))))
            else:
                r["cat_sep"] = float(d[j])
        rows.append(r)
    P = pd.DataFrame(rows); P.to_csv(os.path.join(DEEP, o.tid + "_psf.csv"), index=False)
    c = ["filt", "ep", "det", "conc_02_04", "comp_median", "comp_sigma", "conc_z", "n_flagged_px_core", "core_bits", "frac_comp_core_saturated", "frac_comp_core_jump", "peak_pixel", "faintest_saturated_flagged_pixel_in_stamp",
         "brightest_unflagged_pixel_in_stamp", "cat_image_flags", "cat_psf_flags", "cat_sharpness", "cat_sharpness_field_median", "cat_sharpness_field_sigma", "cat_roundness1", "cat_gof_over_flux", "cat_psf_AB"]
    print(P[[x for x in c if x in P]].round(3).to_string())
    # widths on the stacks
    wr = []
    for filt in sorted(set(o.filt)):
        for ep in sorted(set(o.ep[o.filt == filt])):
            if ep == "E1":
                continue
            im, off, kk = o.stack(filt, ep)
            ok = (np.abs(off[:, 0]) < CEN * S - 0.6) & (np.abs(off[:, 1]) < CEN * S - 0.6)
            W = []; Fl = []
            for i in range(len(off)):
                if not ok[i]:
                    W.append(np.nan); Fl.append(np.nan); continue
                e, n, s = centroid(im, *off[i]); W.append(width(im, e, n) if np.isfinite(e) else np.nan); Fl.append(apflux(im, *off[i]))
            W = np.array(W); Fl = np.array(Fl); iso = np.array([np.sum(np.hypot(*(off - off[i]).T) < 0.6) == 1 for i in range(len(off))])
            sim = ok & iso & (Fl > Fl[0] / 3) & (Fl < Fl[0] * 3) & (np.arange(len(off)) > 0) & np.isfinite(W)
            wr.append(dict(id=o.tid, filt=filt, ep=ep, fwhm_moment_arcsec=W[0], comp_median=np.nanmedian(W[sim]) if sim.sum() >= 4 else np.nan,
                           comp_sigma=1.4826 * np.nanmedian(np.abs(W[sim] - np.nanmedian(W[sim]))) if sim.sum() >= 4 else np.nan, n_comp=int(sim.sum())))
    Wd = pd.DataFrame(wr); Wd["z"] = (Wd.fwhm_moment_arcsec - Wd.comp_median) / Wd.comp_sigma; Wd.to_csv(os.path.join(DEEP, o.tid + "_width.csv"), index=False); print(Wd.round(4).to_string(index=False))


def per_exposure(o):
    from astropy.time import Time
    X = o.X.copy(); P = pd.read_csv(os.path.join(DEEP, o.tid + "_psf.csv"))
    with np.errstate(all="ignore"):
        X["dmag_02"] = -2.5 * np.log10(X.f02 / X.fbase02); X["dmag_02_err"] = 1.0857 * X.e02 / np.abs(X.f02)
        X["dmag_04"] = -2.5 * np.log10(X.f04 / X.fbase04); X["dmag_04_err"] = 1.0857 * X.e04 / np.abs(X.f04)
    X["utc_mid"] = [t[:16] for t in Time(X.mjd.values, format="mjd").iso]; X["date"] = X.ep.map(EP_DATE)
    X["rel_flux_02"] = X.f02 / X.fbase02; X["rel_flux_02_err"] = X.e02 / X.fbase02
    X["n_flagged_px_core"] = P.n_flagged_px_core.values; X["core_bits"] = P.core_bits.values
    X["note"] = np.where(X.ep == "E1", "smeared night", np.where(X.core_bits.str.contains("DO_NOT_USE|TELEGRAPH"), "bad detector pixel inside the 0.2 arcsec aperture", ""))
    cols = ["id", "filt", "date", "utc_mid", "mjd", "exp", "det", "x", "y", "rel_flux_02", "rel_flux_02_err", "dmag_02", "dmag_02_err", "dmag_04", "dmag_04_err", "ncomp", "nsim", "n_flagged_px_core", "core_bits", "note"]
    X = X.sort_values("mjd")[cols]; X.to_csv(os.path.join(DEEP, o.tid + "_per_exposure.csv"), index=False)
    pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200); print(X.drop(columns=["id", "exp", "x", "y"]).round(4).to_string(index=False))
    # 10-12 estimates from each of the three filters of that date
    E4 = importlib.import_module("19_e4"); rows = []
    for fa in ("F158", "F129", "F106"):
        for eb in ("E3", "E5"):
            q = E4.rel(o.z, fa, "E4", "F184", eb)
            if q:
                rows.append(dict(id=o.tid, filter_1012=fa, anchor=EP_DATE[eb], mjd_1012=q["mjd"], dmag_1012_minus_anchor=q["d"], null_sigma=q["null"], n_comp=q["n"], colour_x_target=q["x_target"], colour_x_5pct=q["x_lo"], colour_x_95pct=q["x_hi"]))
    R = pd.DataFrame(rows); R.to_csv(os.path.join(DEEP, o.tid + "_e4.csv"), index=False); print(R.round(4).to_string(index=False))


if __name__ == "__main__":
    tid = sys.argv[1]; o = Obj(tid)
    pairs = [tuple(p.split(":")) for p in (sys.argv[4] if len(sys.argv) > 4 else "F213:E2:E5,F213:E2:E3,F213:E3:E5,F184:E3:E5,F062:E3:E5").split(",")]
    diff(o, pairs); psf(o); per_exposure(o)
