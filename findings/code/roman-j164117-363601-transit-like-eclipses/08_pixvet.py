#!/usr/bin/env python
"""Pixel-level check of a dip: range-request cutouts of the calibrated images during and around the event,
aperture photometry on the pixels, difference image (out minus in) and the centroid of the missing light.

  08_pixvet.py <ds> <det> <date> <sid> <t0_h> <D_h> [--period P_h] [--nin 24] [--nout 36] [--half 12] [--label X]

For dithered data (LMC: 12-step cycle; M13 date 0: 72-step cycle) every in-event frame is differenced against
out-of-event frames taken at the same position of the dither cycle, so that the sub-pixel sampling matches.
Outputs: work/exoplanet/vet/<label>.npz (cutouts), <label>.json (numbers), <label>.png (figure).
The cutout reader is code/m13/calcut.py (imported, not modified).
"""
import os, sys, json, argparse
import numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(__file__))
from tlib import *
sys.path.insert(0, os.path.join(ROOT, "code", "m13"))
import calcut

VET = os.path.join(WORK, "vet")
CYCLE = {("m13", 0): 72, ("lmc", 0): 12, ("lmc", 1): 12}


def cal_key(ds, exp, det):
    cfg = DATASETS[ds]
    return f"roman/public/{cfg['prog']}/L2/{exp}_{det}_{cfg['filt'].lower()}_cal.asdf"


def ap_weights(n, cx, cy, r, sub=5):
    o = (np.arange(sub) + 0.5) / sub - 0.5
    yy, xx = np.mgrid[0:n, 0:n]; w = np.zeros((n, n))
    for dy in o:
        for dx in o:
            w += ((xx + dx - cx) ** 2 + (yy + dy - cy) ** 2 <= r * r)
    return w / sub ** 2


def centroid(im, cx, cy, r=3.5):
    n = im.shape[0]
    yy, xx = np.mgrid[0:n, 0:n]
    m = ((xx - cx) ** 2 + (yy - cy) ** 2 <= r * r) & np.isfinite(im)
    v = np.clip(np.where(m, im, 0), 0, None)
    s = v.sum()
    if s <= 0: return np.nan, np.nan, np.nan
    return (v * xx).sum() / s - cx, (v * yy).sum() / s - cy, v.max() / s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ds"); ap.add_argument("det"); ap.add_argument("date", type=int); ap.add_argument("sid", type=int)
    ap.add_argument("t0", type=float); ap.add_argument("D", type=float)
    ap.add_argument("--period", type=float, default=0.0)
    ap.add_argument("--nin", type=int, default=24); ap.add_argument("--nout", type=int, default=36)
    ap.add_argument("--half", type=int, default=12); ap.add_argument("--threads", type=int, default=6)
    ap.add_argument("--label", default=None)
    a = ap.parse_args()
    ds, det, date, sid = a.ds, a.det, a.date, a.sid
    label = a.label or f"{ds}_{det}_d{date}_{sid}"
    os.makedirs(VET, exist_ok=True)
    S = load_set(ds, det, date)
    ref, inf, t = S["ref"], S["inf"], S["t"]
    i = int(np.flatnonzero(ref.sid.values == sid)[0])
    X, Y = star_xy(ref, inf, np.array([i]))
    mdx = np.nanmedian(np.array(S["dx"][i], "f4")); mdy = np.nanmedian(np.array(S["dy"][i], "f4"))
    px = X[0] + np.nan_to_num(mdx); py = Y[0] + np.nan_to_num(mdy)
    dt = t - a.t0
    if a.period > 0: dt = np.mod(dt + a.period / 2, a.period) - a.period / 2
    inev = np.flatnonzero(np.abs(dt) <= 0.4 * a.D)
    fl = min(max(a.D, 1.0), 2.0)
    outev = np.flatnonzero((np.abs(dt) > 0.5 * a.D + 0.1) & (np.abs(dt) <= 0.5 * a.D + 0.1 + fl))
    cyc = CYCLE.get((ds, date), 1)
    if len(inev) > a.nin: inev = inev[np.round(np.linspace(0, len(inev) - 1, a.nin)).astype(int)]
    if cyc > 1:
        # out-of-event frames at the same dither-cycle positions as the in-event frames (anywhere in the series, clear of the event)
        clear = np.flatnonzero(np.abs(dt) > 0.5 * a.D + 0.1)
        phases = set(inev % cyc)
        cand = clear[np.isin(clear % cyc, list(phases))]
        # nearest in time first
        cand = cand[np.argsort(np.abs(dt[cand]))][:max(a.nout, 2 * len(inev))]
        outev = np.sort(cand)
    elif len(outev) > a.nout:
        outev = outev[np.round(np.linspace(0, len(outev) - 1, a.nout)).astype(int)]
    use = np.unique(np.r_[inev, outev])
    print(f"{label}: star row {i}, ({ref.ra.values[i]:.6f}, {ref.dec.values[i]:.6f}), in-event frames {len(inev)}, out-of-event frames {len(outev)}", flush=True)
    cache = os.path.join(VET, label + ".npz")
    if os.path.exists(cache):
        Z = np.load(cache); data, dq, uidx = Z["data"], Z["dq"], Z["use"]
        assert np.array_equal(uidx, use)
    else:
        def one(j):
            try:
                c = calcut.fetch_cutout(None, None, px[j], py[j], half=a.half, want_dq=True, key=cal_key(ds, inf.exp.values[j], det))
                return c["data"] * c["njy_per_dn"], c["dq"]
            except Exception as e:      # noqa
                print("  cutout failed", inf.exp.values[j], repr(e), flush=True)
                n = 2 * a.half + 1
                return np.full((n, n), np.nan, "f4"), np.zeros((n, n), "u4")
        with ThreadPoolExecutor(a.threads) as ex: res = list(ex.map(one, use))
        data = np.array([r[0] for r in res], "f4"); dq = np.array([r[1] for r in res])
        np.savez_compressed(cache, data=data, dq=dq, use=use, px=px[use], py=py[use], t=t[use])
    n = data.shape[1]; h = a.half
    fx = px[use] - np.round(px[use]) + h; fy = py[use] - np.round(py[use]) + h           # star position inside each cutout
    # common-mode factor of the exposure (primary flux of the search unknown here; PSF-flux median common mode)
    sysf = os.path.join(WORK, "search", ds, f"{det}_d{date}_sys.npz")
    cm = np.load(sysf)["ap04_cm_med"][use] if os.path.exists(sysf) else np.zeros(len(use))
    yy, xx = np.mgrid[0:n, 0:n]
    flux = np.zeros(len(use)); bkg = np.zeros(len(use)); nbad = np.zeros(len(use), int)
    for k in range(len(use)):
        im = data[k]
        ann = ((xx - fx[k]) ** 2 + (yy - fy[k]) ** 2 >= 8 ** 2) & ((xx - fx[k]) ** 2 + (yy - fy[k]) ** 2 <= 11.5 ** 2)
        bkg[k] = np.nanmedian(im[ann])
        w = ap_weights(n, fx[k], fy[k], 3.0)
        flux[k] = np.nansum((im - bkg[k]) * w) / (1 + cm[k])
        nbad[k] = int(((dq[k] & 1) != 0)[w > 0.5].sum())
    is_in = np.isin(use, inev); is_out = np.isin(use, outev)
    good = np.isfinite(flux) & (nbad == 0)
    f_out = np.median(flux[is_out & good]); f_in = np.median(flux[is_in & good])
    e_out = 1.4826 * np.median(np.abs(flux[is_out & good] - f_out)) / np.sqrt(max(1, (is_out & good).sum()))
    e_in = 1.4826 * np.median(np.abs(flux[is_in & good] - f_in)) / np.sqrt(max(1, (is_in & good).sum()))
    depth_pix = 1 - f_in / f_out; e_depth = np.hypot(e_in, e_out) / f_out
    # difference images, dither-matched
    diffs = []; refs = []
    for k in np.flatnonzero(is_in & good):
        if cyc > 1:
            mk = is_out & good & ((use % cyc) == (use[k] % cyc))
        else:
            mk = is_out & good
        if mk.sum() < 1: continue
        r = np.nanmean([(data[q] - bkg[q]) / (1 + cm[q]) for q in np.flatnonzero(mk)], axis=0)
        diffs.append(r - (data[k] - bkg[k]) / (1 + cm[k])); refs.append(r)
    diffs = np.array(diffs); refs = np.array(refs)
    D_im = np.nanmean(diffs, axis=0); R_im = np.nanmean(refs, axis=0)
    cxs, cys = np.mean(fx[is_in & good]), np.mean(fy[is_in & good])
    dxs, dys, _ = centroid(R_im, cxs, cys); dxd, dyd, fmax = centroid(D_im, cxs, cys)
    rng = np.random.default_rng(1); bs = []
    for b in range(200):
        q = rng.integers(0, len(diffs), len(diffs))
        bs.append(centroid(np.nanmean(diffs[q], axis=0), cxs, cys)[:2])
    bs = np.array(bs); ecx, ecy = np.nanstd(bs[:, 0]), np.nanstd(bs[:, 1])
    # is the difference a scaled copy of the star?  least-squares scale within r = 4 px and residual peak elsewhere
    m4 = ((xx - cxs) ** 2 + (yy - cys) ** 2 <= 16) & np.isfinite(D_im) & np.isfinite(R_im)
    scale = float((D_im[m4] * R_im[m4]).sum() / (R_im[m4] ** 2).sum())
    resid = D_im - scale * R_im
    pixnoise = 1.4826 * np.nanmedian(np.abs(D_im[~m4] - np.nanmedian(D_im[~m4])))
    off = ~((xx - cxs) ** 2 + (yy - cys) ** 2 <= 2.5 ** 2)
    jmax = np.nanargmax(np.where(off, D_im, -np.inf)); ymax, xmax = np.unravel_index(jmax, D_im.shape)
    # thirds of the event (moving-object test): centroid of the difference in the first / last half of the in-event frames
    half_c = []
    kin = np.flatnonzero(is_in & good)
    if len(diffs) >= 6:
        for sl in (slice(0, len(diffs) // 2), slice(len(diffs) // 2, None)):
            half_c.append(centroid(np.nanmean(diffs[sl], axis=0), cxs, cys)[:2])
    # neighbours in the reference catalogue within 12 pixels
    d2 = (ref.x_psf.values - ref.x_psf.values[i]) ** 2 + (ref.y_psf.values - ref.y_psf.values[i]) ** 2
    nb = np.flatnonzero((d2 < 12 ** 2) & (d2 > 0))
    neigh = [dict(sid=int(ref.sid.values[q]), dx=float(ref.x_psf.values[q] - ref.x_psf.values[i]), dy=float(ref.y_psf.values[q] - ref.y_psf.values[i]),
                  dmag=float(-2.5 * np.log10(ref.psf_flux.values[q] / ref.psf_flux.values[i]))) for q in nb[np.argsort(d2[nb])][:8]]
    out = dict(label=label, ds=ds, det=det, date=date, sid=sid, ra=float(ref.ra.values[i]), dec=float(ref.dec.values[i]),
               t0=a.t0, D=a.D, period=a.period, n_in=int((is_in & good).sum()), n_out=int((is_out & good).sum()), n_pairs=int(len(diffs)),
               depth_pix=float(depth_pix), depth_pix_err=float(e_depth), f_out_njy=float(f_out),
               star_centroid=[float(dxs), float(dys)], diff_centroid=[float(dxd), float(dyd)], diff_centroid_err=[float(ecx), float(ecy)],
               diff_minus_star_pix=[float(dxd - dxs), float(dyd - dys)], diff_frac_brightest_pixel=float(fmax),
               scale_fit=scale, resid_max_over_noise=float(np.nanmax(np.abs(resid[m4])) / pixnoise) if pixnoise > 0 else None,
               offstar_max_over_noise=float(D_im[ymax, xmax] / pixnoise) if pixnoise > 0 else None, offstar_max_pos=[int(xmax - round(cxs)), int(ymax - round(cys))],
               diff_peak_over_noise=float(np.nanmax(D_im[m4]) / pixnoise) if pixnoise > 0 else None,
               half_centroids=[[float(v) for v in hc] for hc in half_c], dq_flagged_frames=int((nbad > 0).sum()),
               dq_or_in_aperture=int(np.bitwise_or.reduce([int(np.bitwise_or.reduce(dq[k][ap_weights(n, fx[k], fy[k], 3.0) > 0.5])) for k in range(len(use))])),
               bkg_in=float(np.median(bkg[is_in])), bkg_out=float(np.median(bkg[is_out])), neighbours=neigh)
    json.dump(out, open(os.path.join(VET, label + ".json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "neighbours"}, indent=1))
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 4, figsize=(17, 4.2))
    v = np.nanpercentile(R_im, 99.5)
    ax[0].imshow(R_im, origin="lower", cmap="gray_r", vmin=-0.02 * v, vmax=v); ax[0].set_title("mean out-of-event (matched frames)")
    ax[1].imshow(R_im - D_im, origin="lower", cmap="gray_r", vmin=-0.02 * v, vmax=v); ax[1].set_title("mean in-event")
    vd = max(np.nanmax(np.abs(D_im[m4])), 5 * pixnoise)
    ax[2].imshow(D_im, origin="lower", cmap="RdBu_r", vmin=-vd, vmax=vd); ax[2].set_title("difference: out - in (red = missing light)")
    for q in (0, 1, 2): ax[q].plot([cxs], [cys], "+", color="lime", ms=14, mew=1)
    ax[3].plot(t[use][is_out], flux[is_out] / f_out, "o", color="0.5", ms=3, label="out-of-event frames")
    ax[3].plot(t[use][is_in], flux[is_in] / f_out, "o", color="C3", ms=3, label="in-event frames")
    ax[3].axhline(1, color="k", lw=0.5); ax[3].set_xlabel("hours since start of the series"); ax[3].set_ylabel("pixel aperture flux (r = 3 px) / out-of-event median")
    ax[3].set_title(f"pixel depth {100 * depth_pix:.2f} +- {100 * e_depth:.2f} %"); ax[3].legend(fontsize=7)
    plt.suptitle(f"{label}  RA {out['ra']:.5f} Dec {out['dec']:.5f}   difference centroid - star centroid = ({dxd - dxs:+.2f}, {dyd - dys:+.2f}) +- ({ecx:.2f}, {ecy:.2f}) px", fontsize=9)
    plt.tight_layout(); plt.savefig(os.path.join(VET, label + ".png"), dpi=110)


if __name__ == "__main__":
    main()
