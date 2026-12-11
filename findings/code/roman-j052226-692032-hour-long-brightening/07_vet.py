#!/usr/bin/env python
"""Step 7: candidate vetting - catalogue-level checks plus pixel-level verification.

For each event (default: every real-sample survivor of 04_select.py) this script
  V1  reports the centroid shift during the event (from the search metrics),
  V2  looks at every catalogued neighbour within 3 arcsec for a correlated or anti-correlated
      (flux-stealing) signal of the same shape,
  V3  tabulates DQ / PSF-fit flags inside and outside the event,
  V5  finds the same star on the other observing date and compares its flux,
  V4  fetches 25x25 pixel cutouts of the calibrated images for EVERY exposure of that
      detector/date with HTTP range requests (no full cal file is stored), and does
      independent photometry: (a) aperture photometry on the direct cutouts, (b) difference
      imaging against out-of-event frames whose sub-pixel pointing phase matches (integer
      shifts only, no interpolation), then measures the difference flux, its centroid, how
      concentrated it is (cosmic ray / hot pixel test), whether it moves (asteroid test) and
      whether it follows the star or a fixed detector pixel.
Outputs (work/lmc/vet/): cut_{tag}.npz (cutouts), vet_{tag}.png (figure), vet_summary.csv

  07_vet.py                       # all real survivors
  07_vet.py --list file.csv --sign -1 --label ecl   # other events (e.g. dips), same code
"""
import os, sys, json, argparse, warnings, glob
import numpy as np, pandas as pd
warnings.simplefilter("ignore")
sys.path.insert(0, os.path.dirname(__file__))
from lcsearch import *
from calcut import fetch_cutout
from shapes import shape_tests
from concurrent.futures import ThreadPoolExecutor

RES = os.path.join(WORK, "results"); VET = os.path.join(WORK, "vet"); SEARCH = os.path.join(WORK, "search")
HALF = 12
R_AP = 3.0
DT_H = 1.9466 / 60


def ap_weights(n, cx, cy, r, sub=5):
    """Fractional pixel weights of a circular aperture (sub-sampled) on an n x n grid."""
    o = (np.arange(sub) + 0.5) / sub - 0.5
    yy, xx = np.mgrid[0:n, 0:n]
    w = np.zeros((n, n))
    for dy in o:
        for dx in o:
            w += ((xx + dx - cx) ** 2 + (yy + dy - cy) ** 2) <= r * r
    return w / sub ** 2


def get_cutouts(det, date, sid, ref, inf, nthreads=12):
    os.makedirs(VET, exist_ok=True)
    f = os.path.join(VET, f"cut_{det}_d{date}_{sid}.npz")
    if os.path.exists(f):
        return dict(np.load(f, allow_pickle=True))
    row = ref[ref.sid == sid].index[0]
    X, Y = star_xy(ref, inf, np.array([row]))
    X, Y = X[0], Y[0]
    sizes = load_sizes()
    def one(i):
        try:
            c = fetch_cutout(inf.exp.values[i], det, X[i], Y[i], half=HALF, sizes=sizes)
            return i, c["data"], c["dq"], c["x0"], c["y0"], c["njy_per_dn"], ""
        except Exception as e:
            return i, None, None, 0, 0, np.nan, repr(e)
    n = len(inf); S = 2 * HALF + 1
    data = np.full((n, S, S), np.nan, "f4"); dq = np.zeros((n, S, S), "u4"); x0 = np.zeros(n, int); y0 = np.zeros(n, int)
    zp = np.full(n, np.nan); err = [""] * n
    with ThreadPoolExecutor(nthreads) as p:
        for i, d, q, a, b, z, e in p.map(one, range(n)):
            if d is not None: data[i] = d; dq[i] = q
            x0[i], y0[i], zp[i], err[i] = a, b, z, e
    out = dict(data=data, dq=dq, x0=x0, y0=y0, zp=zp, X=X, Y=Y, err=np.array(err))
    np.savez_compressed(f, **out)
    return out


def shape_fit(y, shape, good):
    """Linear fit y = b + a*shape on `good` points; returns a, sigma_a (from residual MAD), b."""
    g = good & np.isfinite(y)
    if g.sum() < 10: return np.nan, np.nan, np.nan
    A = np.c_[np.ones(g.sum()), shape[g]]
    c, *_ = np.linalg.lstsq(A, y[g], rcond=None)
    res = y[g] - A @ c
    s = 1.4826 * np.median(np.abs(res - np.median(res)))
    cov = np.linalg.inv(A.T @ A) * s * s
    return float(c[1]), float(np.sqrt(cov[1, 1])), float(c[0])


def vet_one(ev, sign=1, label="cand", nthreads=12, make_plot=True):
    det, date, sid = ev["det"], int(ev["date"]), int(ev["sid"])
    S = load_set(det, date)
    ref, inf, t = S["ref"], S["inf"], S["t"]
    ne = len(t); ti = np.arange(ne, dtype="f8")
    ep = pd.read_csv(os.path.join(SEARCH, f"{det}_d{date}_epochs.csv"))
    okexp = ~ep.bad.values
    row = int(ref[ref.sid == sid].index[0])
    shape = pspl_excess(ti, ev["i0"], ev["tE"], ev["u0"]) / (pspl_A(ev["u0"]) - 1)
    inev = shape >= 0.5; base = shape < 0.1
    out = dict(det=det, date=date, sid=sid, label=label)
    cm = 1 + ep.cm.values
    # ------------------------------------------------------------------ catalogue light curves
    F = np.array(S["psf"][row], "f8"); Fa = np.array(S["ap02"][row], "f8")
    pfl = np.asarray(S["pflag"][row]); ifl = np.asarray(S["iflag"][row])
    good = np.isfinite(F) & okexp & ((pfl & BAD_PFLAG) == 0) & ((ifl & 1) == 0)
    med = np.nanmedian(F[good]); out["F146_AB"] = float(ab_mag(med)); out["flux_med_nJy"] = float(med)
    a_cat, ea_cat, _ = shape_fit(F / cm, shape, good)
    a_ap, ea_ap, _ = shape_fit(Fa / cm, shape, good)
    out.update(dF_cat_nJy=a_cat, e_dF_cat=ea_cat, dF_ap02_nJy=a_ap, e_dF_ap02=ea_ap)
    # V3 flags
    for nm, b in (("donotuse", 0), ("saturated", 1), ("jump", 2), ("gw", 4), ("persist", 5)):
        v = ((ifl >> b) & 1).astype(bool) & (ifl != 255)
        out[f"frac_{nm}_in"] = float(v[inev].mean()) if inev.any() else np.nan
        out[f"frac_{nm}_out"] = float(v[base].mean()) if base.any() else np.nan
    out["frac_missing_in"] = float((~np.isfinite(np.array(S['psf'][row], 'f8')))[inev].mean()) if inev.any() else np.nan
    out["pflag_or_in"] = int(np.bitwise_or.reduce(pfl[inev & (pfl >= 0)])) if (inev & (pfl >= 0)).any() else 0
    out["ref_image_flags"] = int(ref.image_flags.values[row])
    out["ref_is_extended"] = bool(ref.is_extended.values[row]); out["ref_sharpness"] = float(ref.sharpness.values[row])
    out["ref_nn_distance_arcsec"] = float(ref.nn_distance.values[row])
    # V2 neighbours within 3 arcsec (27.3 pix)
    d = np.hypot(ref.x_psf.values - ref.x_psf.values[row], ref.y_psf.values - ref.y_psf.values[row])
    nb = np.where((d < 3.0 / 0.11) & (d > 0))[0]
    nbrows = []
    for j in nb:
        Fj = np.array(S["psf"][j], "f8")
        gj = np.isfinite(Fj) & okexp
        aj, eaj, _ = shape_fit(Fj / cm, shape, gj)
        nbrows.append(dict(sid=int(ref.sid.values[j]), sep_arcsec=float(d[j] * 0.11), mag=float(ab_mag(np.nanmedian(Fj))),
                           dF_nJy=aj, snr=aj / eaj if eaj and np.isfinite(eaj) else np.nan, nvalid=int(gj.sum())))
    nbt = pd.DataFrame(nbrows)
    out["n_neighbours_3as"] = len(nbt)
    if len(nbt):
        k = nbt.snr.abs().fillna(0).idxmax()
        out["nb_max_abs_snr"] = float(nbt.snr[k]); out["nb_max_dF_ratio"] = float(nbt.dF_nJy[k] / a_cat) if a_cat else np.nan
        out["nb_max_sep"] = float(nbt.sep_arcsec[k]); out["nb_max_mag"] = float(nbt.mag[k])
        out["nb_min_sep"] = float(nbt.sep_arcsec.min())
        sig = nbt[(nbt.snr.abs() >= 5) & (nbt.dF_nJy.abs() >= 0.3 * abs(a_cat))]
        out["V2_neighbours_ok"] = bool(len(sig) == 0)
        # summed flux of the star and everything within 1 arcsec (flux conservation test)
        close = nb[d[nb] < 1.0 / 0.11]
        if len(close):
            Fs = F.copy(); gs = good.copy()
            for j in close:
                Fj = np.array(S["psf"][j], "f8"); Fs = Fs + Fj; gs &= np.isfinite(Fj)
            asum, easum, _ = shape_fit(Fs / cm, shape, gs)
            out["dF_sum1as_nJy"] = asum; out["e_dF_sum1as"] = easum
    else:
        out["V2_neighbours_ok"] = True
    # V1 centroid
    out["cdx"], out["cdy"] = ev.get("cdx", np.nan), ev.get("cdy", np.nan)
    out["cdx_sig"], out["cdy_sig"] = ev.get("cdx_sig", np.nan), ev.get("cdy_sig", np.nan)
    out["V1_centroid_ok"] = bool(all(abs(out[k]) < 0.1 for k in ("cdx", "cdy") if np.isfinite(out[k])) and
                                 all(abs(out[k]) < 5 for k in ("cdx_sig", "cdy_sig") if np.isfinite(out[k])))
    out["V3_flags_ok"] = bool(out["frac_saturated_in"] == 0 and out["frac_donotuse_in"] == 0 and out["frac_persist_in"] == 0)
    # V5 other date
    od = 1 - date
    best = None
    for f in sorted(glob.glob(os.path.join(SEARCH, f"*_d{od}_stars.parquet"))):
        s = pd.read_parquet(f, columns=["sid", "ra", "dec", "mag", "sigma", "qual", "det", "x", "y", "S_pos", "S_neg", "eta"])
        sep = np.hypot((s.ra.values - ev["ra"]) * np.cos(np.radians(ev["dec"])), s.dec.values - ev["dec"]) * 3600
        k = int(np.argmin(sep))
        if sep[k] < 0.3 and (best is None or sep[k] < best[0]): best = (float(sep[k]), s.iloc[k])
    if best is not None:
        o = best[1]
        out.update(other_det=o.det, other_sid=int(o.sid), other_sep=best[0], other_mag=float(o.mag), other_dmag=float(o.mag - out["F146_AB"]),
                   other_S_pos=float(o.S_pos), other_S_neg=float(o.S_neg), other_eta=float(o.eta))
        out["V5_other_date_ok"] = bool(abs(out["other_dmag"]) < 0.1)
    else:
        out["V5_other_date_ok"] = None
    # light curve of the same star on the other date (variability outside the event night)
    oth = None
    if best is not None:
        try:
            So = load_set(out["other_det"], od, names=("psf", "pflag", "iflag"))
            epo = pd.read_csv(os.path.join(SEARCH, f"{out['other_det']}_d{od}_epochs.csv"))
            ro = int(So["ref"][So["ref"].sid == out["other_sid"]].index[0])
            nb = 12

            def binned(Frow, prow):
                Fo = np.array(Frow, "f8") / (1 + epo.cm.values)
                go = np.isfinite(Fo) & ~epo.bad.values & ((np.asarray(prow) & BAD_PFLAG) == 0)
                if go.sum() < 50: return None
                yo = Fo / np.nanmedian(Fo[go]) - 1
                so = 1.4826 * np.nanmedian(np.abs(yo[go] - np.nanmedian(yo[go])))
                nbin = len(yo) // nb
                bm = np.array([np.mean(yo[k * nb:(k + 1) * nb][go[k * nb:(k + 1) * nb]]) if go[k * nb:(k + 1) * nb].sum() >= 6 else np.nan for k in range(nbin)])
                bn = np.array([go[k * nb:(k + 1) * nb].sum() for k in range(nbin)])
                zb = (bm - np.nanmedian(bm)) / (max(so, 1e-6) / np.sqrt(np.maximum(bn, 1)))
                return yo, go, so, bm, zb
            yo, go, so, bm, zb = binned(So["psf"][ro], So["pflag"][ro]); nbin = len(bm)
            out["other_binned_max_abs_sigma"] = float(np.nanmax(np.abs(zb))); out["other_binned_rms_sigma"] = float(np.sqrt(np.nanmean(zb ** 2)))
            out["other_sigma"] = float(so)
            # the same statistic for up to 200 comparison stars (same detector/date, within 0.3 mag, nearest on the
            # detector): raw other-date light curves carry pointing-drift systematics, so only the rank is meaningful
            sto = pd.read_parquet(os.path.join(SEARCH, f"{out['other_det']}_d{od}_stars.parquet"))
            me = sto[sto.sid == out["other_sid"]].iloc[0]
            cmp_ = sto[sto.qual & (np.abs(sto.mag - me.mag) < 0.3) & (sto.sid != me.sid)].copy()
            cmp_["d"] = np.hypot(cmp_.x - me.x, cmp_.y - me.y); cmp_ = cmp_.sort_values("d").head(200)
            sid2row = pd.Series(So["ref"].index.values, index=So["ref"].sid.values)
            rc, mc = [], []
            for s2 in cmp_.sid.values:
                b2 = binned(So["psf"][int(sid2row[s2])], So["pflag"][int(sid2row[s2])])
                if b2 is None: continue
                rc.append(np.sqrt(np.nanmean(b2[4] ** 2))); mc.append(np.nanmax(np.abs(b2[4])))
            if len(rc) >= 20:
                out["other_n_comparison"] = len(rc)
                out["other_binned_rms_percentile"] = float(100 * np.mean(np.array(rc) < out["other_binned_rms_sigma"]))
                out["other_binned_max_percentile"] = float(100 * np.mean(np.array(mc) < out["other_binned_max_abs_sigma"]))
                out["V5b_other_date_steady"] = bool(out["other_binned_rms_percentile"] <= 97.5)
            oth = (So["t"], yo, go, (np.arange(nbin) + 0.5) * nb * DT_H, bm - np.nanmedian(bm))
        except Exception as e:
            out["other_lc_error"] = repr(e)
    # V7 shape tests on the detrended light curve (physical PSPL vs Gaussian vs flare vs finite source)
    try:
        L = np.load(os.path.join(SEARCH, f"{det}_d{date}_lc.npz"))
        kk = int(np.where(L["sid"] == sid)[0][0])
        zz = sign * L["z"][kk]
        sh = shape_tests(zz, float(ev["sigma"]), ev["i0"], ev["tE"], ev["u0"], ev["a"])
        # rescale chi2 so that the out-of-event residuals of the best model have unit variance
        res0 = zz - (ev["b"] + ev["a"] * shape); k2 = float(np.nanmedian(np.abs(res0[base] - np.nanmedian(res0[base]))) * 1.4826) ** 2
        out["chi2_scale"] = k2
        for k_, v_ in sh.items(): out["shape_" + k_] = v_ / k2 if k_.startswith("chi2") else v_
        best_alt = np.nanmin([out.get("shape_chi2_gauss", np.nan), out.get("shape_chi2_flare", np.nan)])
        out["dchi2_physPSPL_minus_bestalt"] = float(out["shape_chi2_pspl_phys"] - best_alt)
        out["V7_shape_ok"] = bool(out["dchi2_physPSPL_minus_bestalt"] <= 16.0)
        # dither-phase uniformity (date B: 12-step pointing pattern): amplitude of the fitted bump measured separately
        # in each of the 12 phases (exposure index mod 12).  A fixed-detector-pixel artefact would load on few phases.
        mdl = ev["a"] * shape; ph = np.arange(len(zz)) % 12; gz = np.isfinite(zz) & (shape > 0.2)
        amps, eamp = [], []
        for q in range(12):
            mq = gz & (ph == q)
            if mq.sum() >= 2 and (mdl[mq] ** 2).sum() > 0:
                amps.append(((zz[mq] - ev["b"]) * mdl[mq]).sum() / (mdl[mq] ** 2).sum()); eamp.append(np.sqrt(k2 / (mdl[mq] ** 2).sum()))
        if len(amps) >= 6:
            amps = np.array(amps); eamp = np.array(eamp)
            out["phase_n"] = len(amps); out["phase_amp_min"] = float(amps.min()); out["phase_amp_max"] = float(amps.max())
            out["phase_chi2"] = float((((amps - np.average(amps, weights=1 / eamp ** 2)) / eamp) ** 2).sum())
    except Exception as e:
        out["shape_error"] = repr(e); out["V7_shape_ok"] = None
    # ------------------------------------------------------------------ pixel level
    C = get_cutouts(det, date, sid, ref, inf, nthreads)
    data, dq, X, Y, zp = C["data"], C["dq"], C["X"], C["Y"], C["zp"]
    nfail = int((np.char.str_len(C["err"].astype(str)) > 0).sum()); out["n_cutout_fail"] = nfail
    Sx = 2 * HALF + 1
    mdx = np.nanmedian(np.array(S["dx"][row], "f8")); mdy = np.nanmedian(np.array(S["dy"][row], "f8"))
    px = X + mdx - C["x0"]; py = Y + mdy - C["y0"]           # star position inside each cutout
    yy, xx = np.mgrid[0:Sx, 0:Sx]
    Fpix = np.full(ne, np.nan); peakfrac_dir = np.full(ne, np.nan)
    for i in range(ne):
        if not np.isfinite(data[i]).all(): continue
        rr = np.hypot(xx - px[i], yy - py[i])
        bkg = np.median(data[i][(rr > 7) & (rr < 11.5)])
        w = ap_weights(Sx, px[i], py[i], R_AP)
        Fpix[i] = ((data[i] - bkg) * w).sum() * zp[i]
    gp = np.isfinite(Fpix) & okexp
    a_pix, ea_pix, b_pix = shape_fit(Fpix / cm, shape, gp)
    out.update(dF_pixap_nJy=a_pix, e_dF_pixap=ea_pix, pixap_base_nJy=b_pix)
    # difference imaging with phase-matched, integer-shifted out-of-event references
    fx = px - np.round(px); fy = py - np.round(py)
    refpool = np.where(base & gp)[0]
    Dstack = np.full((ne, Sx, Sx), np.nan, "f4"); dFd = np.full(ne, np.nan); nref = np.zeros(ne, int)
    c0 = HALF
    BADDQ = 1 | (1 << 1) | (1 << 10) | (1 << 30)
    for i in range(ne):
        if not np.isfinite(data[i]).all(): continue
        dd = np.hypot(((fx[refpool] - fx[i] + 0.5) % 1) - 0.5, ((fy[refpool] - fy[i] + 0.5) % 1) - 0.5)
        cand = refpool[(dd < 0.15) & (refpool != i)]
        if len(cand) < 3: continue
        cand = cand[np.argsort(dd[(dd < 0.15) & (refpool != i)])][:8]
        stack = []
        for j in cand:
            sx_ = int(np.round(px[j] - px[i])); sy_ = int(np.round(py[j] - py[i]))
            im = np.full((Sx, Sx), np.nan, "f4")
            ys = slice(max(0, sy_), min(Sx, Sx + sy_)); yd = slice(max(0, -sy_), min(Sx, Sx - sy_))
            xs = slice(max(0, sx_), min(Sx, Sx + sx_)); xd = slice(max(0, -sx_), min(Sx, Sx - sx_))
            im[yd, xd] = (data[j] / cm[j])[ys, xs]
            stack.append(im)
        refim = np.nanmedian(np.array(stack), axis=0)
        D = data[i] / cm[i] - refim
        # shift so the star sits at the cutout centre (integer) for stacking
        sx_ = int(np.round(px[i])) - c0; sy_ = int(np.round(py[i])) - c0
        Dc = np.full((Sx, Sx), np.nan, "f4")
        ys = slice(max(0, sy_), min(Sx, Sx + sy_)); yd = slice(max(0, -sy_), min(Sx, Sx - sy_))
        xs = slice(max(0, sx_), min(Sx, Sx + sx_)); xd = slice(max(0, -sx_), min(Sx, Sx - sx_))
        Dc[yd, xd] = D[ys, xs]
        Dstack[i] = Dc; nref[i] = len(cand)
        w = ap_weights(Sx, c0 + fx[i], c0 + fy[i], R_AP)
        rr = np.hypot(xx - c0, yy - c0)
        bk = np.nanmedian(Dc[(rr > 6) & (rr < 11)])
        v = (Dc - bk) * w
        if np.isfinite(v[w > 0]).all(): dFd[i] = v.sum() * zp[i]
    gd = np.isfinite(dFd) & okexp
    a_d, ea_d, b_d = shape_fit(dFd, shape, gd)
    out.update(dF_diff_nJy=a_d, e_dF_diff=ea_d, n_diff_epochs=int(gd.sum()), n_diff_in_event=int((gd & inev).sum()))
    # stacked difference image in the event and a control stack outside it
    win = gd & inev; wout = gd & base
    def stack_img(m, wts=None):
        if m.sum() == 0: return np.full((Sx, Sx), np.nan)
        return np.nanmean(Dstack[m], axis=0)
    Din = stack_img(win); Dout = stack_img(wout)
    rr = np.hypot(xx - c0, yy - c0); apm = rr <= R_AP + 0.5
    def centroid(im):
        v = np.where(apm & np.isfinite(im), im, 0.0) * sign
        v = np.clip(v, 0, None); s = v.sum()
        if s <= 0: return np.nan, np.nan, np.nan
        return float((v * xx).sum() / s - c0), float((v * yy).sum() / s - c0), float(v.max() / s)
    cx_, cy_, pk = centroid(Din)
    out.update(diff_cx=cx_, diff_cy=cy_, diff_peakfrac=pk)
    # the star's own direct-image concentration (same statistic) for comparison
    dstk = []
    for i in np.where(gp & base)[0][:60]:
        sx_ = int(np.round(px[i])) - c0; sy_ = int(np.round(py[i])) - c0
        im = np.roll(np.roll(data[i], -sy_, 0), -sx_, 1); dstk.append(im - np.median(im))
    direct = np.nanmean(np.array(dstk), axis=0) if dstk else np.full((Sx, Sx), np.nan)
    v = np.clip(np.where(apm, direct, 0), 0, None); out["direct_peakfrac"] = float(v.max() / v.sum()) if v.sum() > 0 else np.nan
    # motion test: centroid of the difference in the first vs second half of the event
    idx = np.where(win)[0]
    if len(idx) >= 4:
        h1 = np.zeros(ne, bool); h2 = np.zeros(ne, bool); h1[idx[:len(idx) // 2]] = True; h2[idx[len(idx) // 2:]] = True
        c1 = centroid(stack_img(h1)); c2 = centroid(stack_img(h2))
        out["diff_motion_pix"] = float(np.hypot(c2[0] - c1[0], c2[1] - c1[1]))
        # null distribution of the same statistic: 200 random (not time-ordered) half splits of the in-event epochs
        rng = np.random.default_rng(4242); nul = []
        for _ in range(200):
            pp = rng.permutation(idx); g1 = np.zeros(ne, bool); g2 = np.zeros(ne, bool)
            g1[pp[:len(idx) // 2]] = True; g2[pp[len(idx) // 2:]] = True
            q1 = centroid(stack_img(g1)); q2 = centroid(stack_img(g2)); nul.append(np.hypot(q2[0] - q1[0], q2[1] - q1[1]))
        nul = np.array(nul); nul = nul[np.isfinite(nul)]
        if len(nul) > 20:
            out["diff_motion_null_median"] = float(np.median(nul)); out["diff_motion_null_p95"] = float(np.percentile(nul, 95))
            out["diff_motion_percentile"] = float(100 * np.mean(nul < out["diff_motion_pix"]))
    else:
        out["diff_motion_pix"] = np.nan
    # in-event DQ bits at the star core (3x3) and detector-pixel coincidence
    core_bits = 0
    for i in np.where(inev)[0]:
        yy0 = int(np.round(py[i])); xx0 = int(np.round(px[i]))
        core_bits |= int(np.bitwise_or.reduce(dq[i][max(0, yy0 - 1):yy0 + 2, max(0, xx0 - 1):xx0 + 2].ravel()))
    out["dq_or_core_in_event"] = core_bits
    out["star_pix_range_in_event"] = float(np.hypot(np.ptp(X[inev]), np.ptp(Y[inev]))) if inev.any() else np.nan
    out["min_edge_dist_pix"] = float(min(X.min(), Y.min(), 4087 - X.max(), 4087 - Y.max()))
    exp_ratio = 0.80           # ~encircled energy of a 3-pixel (0.33") radius aperture
    out["pix_over_cat"] = float(a_d / a_cat) if a_cat else np.nan
    snr_d = a_d / ea_d if ea_d else np.nan
    out["diff_snr"] = float(snr_d)
    out["V4_pixel_ok"] = bool(np.isfinite(snr_d) and sign * snr_d >= 5 and 0.5 <= out["pix_over_cat"] <= 1.5 and
                              np.isfinite(cx_) and np.hypot(cx_, cy_) <= 0.6 and pk <= max(0.6, 1.3 * out["direct_peakfrac"]) and
                              (not np.isfinite(out["diff_motion_pix"]) or out["diff_motion_pix"] <= 0.7))
    if make_plot:
        plot(ev, out, t, F / cm, Fa / cm, Fpix / cm, dFd, shape, good, gp, gd, nbt, S, cm, okexp, direct, Din, Dout, label, a_cat, sign, oth)
    return out, nbt


def plot(ev, out, t, F, Fa, Fpix, dFd, shape, good, gp, gd, nbt, S, cm, okexp, direct, Din, Dout, label, a_cat, sign, oth=None):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    BLUE, ORANGE, AQUA, INK, GREY = "#257de0", "#f47230", "#00b894", "#191919", "#8a8a8a"
    det, date, sid = out["det"], out["date"], out["sid"]
    fig = plt.figure(figsize=(13, 9.5))
    gs = fig.add_gridspec(4, 4, height_ratios=[1, 1, 1, 1.15], hspace=0.45, wspace=0.3)
    t0 = np.interp(ev["i0"], np.arange(len(t)), t); hw = ev["hwhm"] * DT_H
    zoom = (max(t.min(), t0 - 8 * hw - 0.3), min(t.max(), t0 + 8 * hw + 0.3))
    med = np.nanmedian(F[good])
    model = (np.nanmedian(F[good & (shape < 0.1)]) + a_cat * shape) / med
    def lc(ax, y, g, color, lab, zoomed):
        ax.plot(t[g], y[g], ".", ms=3, color=color, label=lab)
        ax.set_xlim(*(zoom if zoomed else (t.min() - 0.1, t.max() + 0.1)))
        ax.grid(alpha=0.25); ax.tick_params(labelsize=8)
    for col, zoomed in ((slice(0, 2), False), (slice(2, 4), True)):
        ax = fig.add_subplot(gs[0, col]); lc(ax, F / med, good, BLUE, "catalogue PSF flux", zoomed)
        ax.plot(t, model, "-", lw=1.2, color=INK, label="PSPL fit")
        ax.set_ylabel("flux / median", fontsize=8); ax.legend(fontsize=7, loc="upper right")
        ax.set_title(("full series" if not zoomed else "zoom on event") + f" - {det} date {'A' if date == 0 else 'B'} sid {sid}  F146={out['F146_AB']:.2f}", fontsize=9)
        ax = fig.add_subplot(gs[1, col]); lc(ax, Fa / np.nanmedian(Fa[good]), good, ORANGE, 'catalogue 0.2" aperture flux', zoomed)
        ax.set_ylabel("flux / median", fontsize=8); ax.legend(fontsize=7, loc="upper right")
        if zoomed and oth is not None:
            ax = fig.add_subplot(gs[2, col]); to, yo, go, tb, bm = oth
            ax.plot(to[go], yo[go], ".", ms=3, color=GREY, label=f"same star, other date ({'B' if date == 0 else 'A'}): PSF flux / median - 1")
            ax.plot(tb, bm, "o-", ms=3, lw=1, color=BLUE, label="12-exposure means")
            ax.grid(alpha=0.25); ax.tick_params(labelsize=8); ax.legend(fontsize=7, loc="upper right")
            ax.set_xlabel("hours since first exposure of that date", fontsize=8)
        else:
            ax = fig.add_subplot(gs[2, col])
            lc(ax, dFd, gd, AQUA, f"pixel difference flux (r={R_AP:g} pix), this work", zoomed)
            ax.plot(t, out["dF_diff_nJy"] * shape, "-", lw=1.2, color=INK, label="same shape, fitted amplitude")
            ax.set_ylabel("difference flux (nJy)", fontsize=8); ax.set_xlabel("hours since first exposure", fontsize=8); ax.legend(fontsize=7, loc="upper right")
    ims = [(direct, "direct stack (baseline)"), (Din, "difference stack, in event"), (Dout, "difference stack, out of event (control)")]
    vmax = np.nanmax(np.abs(Din)) if np.isfinite(Din).any() else 1
    for k, (im, ttl) in enumerate(ims):
        ax = fig.add_subplot(gs[3, k])
        if k == 0:
            ax.imshow(np.arcsinh(im / max(np.nanpercentile(im, 60), 1e-3)), origin="lower", cmap="gray")
        else:
            ax.imshow(im, origin="lower", cmap="RdBu_r", vmin=-vmax, vmax=vmax)
        ax.plot([HALF], [HALF], "+", color="#191919" if k else "#f47230", ms=10, mew=1)
        ax.set_title(ttl, fontsize=8); ax.set_xticks([]); ax.set_yticks([])
    ax = fig.add_subplot(gs[3, 3]); ax.axis("off")
    txt = [f"RA, Dec = {ev['ra']:.5f}, {ev['dec']:.5f}", f"t0 = {t0:.2f} h, HWHM = {hw * 60:.1f} min, u0 = {ev['u0']:.2f}",
           f"dF cat = {out['dF_cat_nJy']:.0f} +- {out['e_dF_cat']:.0f} nJy", f"dF ap02 = {out['dF_ap02_nJy']:.0f} +- {out['e_dF_ap02']:.0f} nJy",
           f"dF pixel diff = {out['dF_diff_nJy']:.0f} +- {out['e_dF_diff']:.0f} nJy", f"diff centroid = ({out['diff_cx']:.2f}, {out['diff_cy']:.2f}) pix",
           f"peak-pixel fraction diff / direct = {out['diff_peakfrac']:.2f} / {out['direct_peakfrac']:.2f}",
           f"neighbours < 3\": {out['n_neighbours_3as']}, max |S/N| {out.get('nb_max_abs_snr', float('nan')):.1f}",
           f"chi2: PSPL(fs<=1) {out.get('shape_chi2_pspl_phys', float('nan')):.0f}  Gauss {out.get('shape_chi2_gauss', float('nan')):.0f}  flare {out.get('shape_chi2_flare', float('nan')):.0f}",
           f"V1 {out['V1_centroid_ok']}  V2 {out['V2_neighbours_ok']}  V3 {out['V3_flags_ok']}", f"V4 {out['V4_pixel_ok']}  V5 {out['V5_other_date_ok']}  V7 {out.get('V7_shape_ok')}"]
    ax.text(0, 1, "\n".join(txt), va="top", fontsize=8, family="monospace", color="#191919")
    fig.savefig(os.path.join(VET, f"vet_{label}_{det}_d{date}_{sid}.png"), dpi=70, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", default=os.path.join(RES, "survivors_real.csv"))
    ap.add_argument("--sign", type=int, default=1); ap.add_argument("--label", default="cand")
    ap.add_argument("--max", type=int, default=1000); ap.add_argument("--threads", type=int, default=12)
    a = ap.parse_args()
    os.makedirs(VET, exist_ok=True)
    evs = pd.read_csv(a.list).head(a.max)
    rows = []; nbs = []
    for _, ev in evs.iterrows():
        try:
            o, nbt = vet_one(ev.to_dict(), sign=a.sign, label=a.label, nthreads=a.threads)
            rows.append(o); nbt["cand_det"] = o["det"]; nbt["cand_date"] = o["date"]; nbt["cand_sid"] = o["sid"]; nbs.append(nbt)
            print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in o.items() if k.startswith("V") or k in ("det", "date", "sid", "dF_cat_nJy", "dF_diff_nJy", "e_dF_diff", "pix_over_cat", "diff_cx", "diff_cy", "diff_peakfrac", "direct_peakfrac", "nb_max_abs_snr")}, flush=True)
        except Exception as e:
            import traceback; traceback.print_exc()
            rows.append(dict(det=ev["det"], date=ev["date"], sid=ev["sid"], label=a.label, error=repr(e)))
    pd.DataFrame(rows).to_csv(os.path.join(VET, f"vet_summary_{a.label}.csv"), index=False)
    if nbs: pd.concat(nbs, ignore_index=True).to_csv(os.path.join(VET, f"vet_neighbours_{a.label}.csv"), index=False)
