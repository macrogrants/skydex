#!/usr/bin/env python
"""Channel B step 6: pixel-level verification of dip survivors from the calibrated L2 images (program 1018).

For each event, 25x25 pixel cutouts are fetched with HTTP range requests (code/lmc/calcut.py, read-only; no cal file
is stored) for every exposure from 8 before first contact to 8 after last contact (thinned to <= --nin if longer, but
always all exposures within 6 of either edge) and for --nout baseline exposures spread over the rest of the series.
Independent measurements:
  P1 aperture photometry (r = 1.5, 3, 5 pix, local annulus sky) at the predicted star position: does the dip appear,
     with what depth, and does its flux decrement grow with radius as a point source at the star would?
  P2 difference image (mean out-of-dip minus mean in-dip, frames shifted to a common sub-pixel position): centroid of
     the lost flux relative to the star (blend / neighbour test) and its concentration (single-pixel artefact test).
  P3 the same decrement measured at every catalogued neighbour within 1.3 arcsec... 12 pix: which source dims.
  P4 data-quality flags of the central pixels in and out of the dip.
Outputs: work/dyson/chanB/vet/cut_{tag}.npz, vet_{tag}.png, vet_summary.csv
"""
import os, sys, argparse, warnings, importlib.util
import numpy as np, pandas as pd
warnings.simplefilter("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "code", "lmc"))
from lcsearch import *                 # noqa
from calcut import fetch_cutout
from concurrent.futures import ThreadPoolExecutor
from scipy.ndimage import shift as ndshift
spec = importlib.util.spec_from_file_location("diplib", os.path.join(HERE, "b01_diplib.py"))
dl = importlib.util.module_from_spec(spec); spec.loader.exec_module(dl)
VET = os.path.join(ROOT, "work", "dyson", "chanB", "vet"); SR = os.path.join(ROOT, "work", "dyson", "chanB", "search")
HALF = 12; CAD_H = 1.9466 / 60


def ap_weights(n, cx, cy, r, sub=5):
    o = (np.arange(sub) + 0.5) / sub - 0.5
    yy, xx = np.mgrid[0:n, 0:n]; w = np.zeros((n, n))
    for dy in o:
        for dx in o:
            w += ((xx + dx - cx) ** 2 + (yy + dy - cy) ** 2) <= r * r
    return w / sub ** 2


def pick_exposures(ne, t1, t4, nin, nout):
    lo, hi = int(np.floor(t1)) - 8, int(np.ceil(t4)) + 8
    ins = np.arange(max(0, lo), min(ne - 1, hi) + 1)
    if len(ins) > nin:
        edge = ins[(np.abs(ins - t1) <= 6) | (np.abs(ins - t4) <= 6)]
        rest = np.setdiff1d(ins, edge)
        rest = rest[np.linspace(0, len(rest) - 1, max(nin - len(edge), 10)).round().astype(int)]
        ins = np.union1d(edge, rest)
    outs = np.setdiff1d(np.arange(ne), np.arange(max(0, lo), min(ne - 1, hi) + 1))
    if len(outs) > nout: outs = outs[np.linspace(0, len(outs) - 1, nout).round().astype(int)]
    return np.union1d(ins, outs)


def vet_one(ev, nin=70, nout=70, threads=8):
    det, date, sid = ev["det"], int(ev["date"]), int(ev["sid"]); tag = f"{det}_d{date}_{sid}"; ev["T14"] = ev["t4"] - ev["t1"]
    S = load_set(det, date); ref, inf = S["ref"], S["inf"]; ne = len(inf); ti = np.arange(ne, dtype="f8")
    row = int(ref[ref.sid == sid].index[0])
    X, Y = star_xy(ref, inf, np.array([row])); X, Y = X[0], Y[0]
    shape = dl.trap_shape(ti, ev["t1"], ev["d_in"], ev["d_flat"], ev["d_eg"])
    f = os.path.join(VET, f"cut_{tag}.npz")
    if os.path.exists(f):
        c = dict(np.load(f, allow_pickle=True))
    else:
        idx = pick_exposures(ne, ev["t1"], ev["t4"], nin, nout); sizes = load_sizes()
        def one(i):
            try:
                c = fetch_cutout(inf.exp.values[i], det, X[i], Y[i], half=HALF, sizes=sizes)
                return i, c["data"], c["dq"], c["x0"], c["y0"], c["njy_per_dn"], ""
            except Exception as e:      # noqa
                return i, None, None, 0, 0, np.nan, repr(e)
        n = len(idx); Sz = 2 * HALF + 1
        data = np.full((n, Sz, Sz), np.nan, "f4"); dq = np.zeros((n, Sz, Sz), "u4"); x0 = np.zeros(n, int); y0 = np.zeros(n, int)
        zp = np.full(n, np.nan); err = [""] * n
        with ThreadPoolExecutor(threads) as p:
            for k, (i, d, q, a, b, z, e) in enumerate(p.map(one, idx)):
                if d is not None: data[k] = d; dq[k] = q
                x0[k], y0[k], zp[k], err[k] = a, b, z, e
        c = dict(idx=idx, data=data, dq=dq, x0=x0, y0=y0, zp=zp, err=np.array(err))
        np.savez_compressed(f, **c)
    idx = c["idx"]; data = c["data"].astype("f8") * c["zp"][:, None, None]; n = len(idx)
    okf = np.isfinite(data).all((1, 2)) & np.isfinite(c["zp"])
    ep = pd.read_csv(os.path.join(SR, f"{det}_d{date}_epochs.csv")); okf &= ~ep.bad.values[idx]
    cx = X[idx] - c["x0"]; cy = Y[idx] - c["y0"]
    sh = shape[idx]
    out = dict(det=det, date=date, sid=sid, n_cut=int(n), n_ok=int(okf.sum()), n_in=int((okf & (sh >= 0.99)).sum()), n_out=int((okf & (sh <= 0)).sum()),
               n_fetch_err=int((c["err"] != "").sum()))
    # P1 aperture photometry
    yy, xx = np.mgrid[0:2 * HALF + 1, 0:2 * HALF + 1]
    phot = {}
    for r in (1.5, 3.0, 5.0):
        fl = np.full(n, np.nan)
        for k in range(n):
            if not okf[k]: continue
            rr = np.hypot(xx - cx[k], yy - cy[k]); sky = np.median(data[k][(rr > 8) & (rr < 11.5)])
            w = ap_weights(2 * HALF + 1, cx[k], cy[k], r)
            fl[k] = ((data[k] - sky) * w).sum()
        phot[r] = fl
        g = okf & np.isfinite(fl)
        A = np.c_[np.ones(g.sum()), -sh[g]]
        co, *_ = np.linalg.lstsq(A, fl[g], rcond=None); res = fl[g] - A @ co
        s = 1.4826 * np.median(np.abs(res - np.median(res))); cov = np.linalg.inv(A.T @ A) * s * s
        out[f"base_r{r}"] = float(co[0]); out[f"dF_r{r}"] = float(co[1]); out[f"e_dF_r{r}"] = float(np.sqrt(cov[1, 1]))
        out[f"depth_r{r}"] = float(co[1] / co[0]); out[f"snr_r{r}"] = float(co[1] / np.sqrt(cov[1, 1]))
    out["dF_cat"] = float(ev["depth_frac"] * np.nanmedian(np.array(S["psf"][row], "f8")))
    out["dF_ratio_r1.5_r3"] = out["dF_r1.5"] / out["dF_r3.0"] if out["dF_r3.0"] else np.nan
    out["dF_ratio_r5_r3"] = out["dF_r5.0"] / out["dF_r3.0"] if out["dF_r3.0"] else np.nan
    out["base_ratio_r1.5_r3"] = out["base_r1.5"] / out["base_r3.0"]; out["base_ratio_r5_r3"] = out["base_r5.0"] / out["base_r3.0"]
    # P2 difference image at a common sub-pixel position
    al = np.full_like(data, np.nan)
    for k in range(n):
        if okf[k]:
            rr = np.hypot(xx - cx[k], yy - cy[k]); sky = np.median(data[k][(rr > 8) & (rr < 11.5)])
            al[k] = ndshift(data[k] - sky, (HALF - cy[k], HALF - cx[k]), order=3, mode="nearest")
    gin = okf & (sh >= 0.5); gout = okf & (sh <= 0)
    if gin.sum() >= 2 and gout.sum() >= 5:
        Iin = np.nanmedian(al[gin], 0); Iout = np.nanmedian(al[gout], 0); D = Iout - Iin
        m = (np.abs(xx - HALF) <= 4) & (np.abs(yy - HALF) <= 4)
        def cen(I):
            v = np.clip(I, 0, None) * m; return (v * xx).sum() / v.sum() - HALF, (v * yy).sum() / v.sum() - HALF
        dxd, dyd = cen(D); dxs, dys = cen(Iout)
        out.update(diff_dx=float(dxd - dxs), diff_dy=float(dyd - dys), diff_off_pix=float(np.hypot(dxd - dxs, dyd - dys)),
                   diff_peak_frac=float(D[m].max() / D[m].sum()), star_peak_frac=float(Iout[m].max() / Iout[m].sum()),
                   diff_sum=float(D[m].sum()), diff_noise=float(1.4826 * np.median(np.abs(D[~m] - np.median(D[~m]))) * np.sqrt(m.sum())))
    else:
        Iin = Iout = D = None
    # P3 neighbours within 12 pix: decrement in r=1.5 pix apertures at their predicted positions
    xr = ref.x_psf.values; yr = ref.y_psf.values
    nb = np.where((np.hypot(xr - xr[row], yr - yr[row]) < 10) & (np.arange(len(ref)) != row))[0]
    nbt = []
    for j in nb:
        Xj, Yj = star_xy(ref, inf, np.array([j])); cxj = Xj[0][idx] - c["x0"]; cyj = Yj[0][idx] - c["y0"]
        fl = np.full(n, np.nan)
        for k in range(n):
            if okf[k] and 2 < cxj[k] < 2 * HALF - 2 and 2 < cyj[k] < 2 * HALF - 2:
                rr = np.hypot(xx - cx[k], yy - cy[k]); sky = np.median(data[k][(rr > 8) & (rr < 11.5)])
                fl[k] = ((data[k] - sky) * ap_weights(2 * HALF + 1, cxj[k], cyj[k], 1.5)).sum()
        g = np.isfinite(fl)
        if g.sum() < 20: continue
        A = np.c_[np.ones(g.sum()), -sh[g]]; co, *_ = np.linalg.lstsq(A, fl[g], rcond=None); res = fl[g] - A @ co
        s = 1.4826 * np.median(np.abs(res - np.median(res))); cov = np.linalg.inv(A.T @ A) * s * s
        nbt.append(dict(sid=int(ref.sid.values[j]), sep_pix=float(np.hypot(xr[j] - xr[row], yr[j] - yr[row])), mag=float(ab_mag(ref.psf_flux.values[j])),
                        dF=float(co[1]), e_dF=float(np.sqrt(cov[1, 1])), base=float(co[0])))
    nbt = pd.DataFrame(nbt)
    out["n_nb_10pix"] = len(nbt)
    if len(nbt):
        k = (nbt.dF / nbt.e_dF).idxmax(); out["nb_max_dF"] = float(nbt.dF[k]); out["nb_max_snr"] = float(nbt.dF[k] / nbt.e_dF[k]); out["nb_max_sep_pix"] = float(nbt.sep_pix[k])
        out["nb_nearest_pix"] = float(nbt.sep_pix.min())
    # P4 flags of the central 3x3 pixels
    dqc = np.array([c["dq"][k][int(round(cy[k])) - 1:int(round(cy[k])) + 2, int(round(cx[k])) - 1:int(round(cx[k])) + 2].max() if okf[k] else 0 for k in range(n)])
    out["dq_nonzero_in"] = float((dqc[gin] != 0).mean()) if gin.any() else np.nan; out["dq_nonzero_out"] = float((dqc[gout] != 0).mean()) if gout.any() else np.nan
    # figure
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    L = np.load(os.path.join(SR, f"{det}_d{date}_lc.npz")); j = np.where(L["sid"] == sid)[0]
    fig, ax = plt.subplots(2, 3, figsize=(15, 8))
    th = ti * CAD_H
    if len(j):
        ax[0, 0].plot(th, 1 + L["r"][j[0]], "k.", ms=3); ax[0, 0].set_title(f"{tag}  F146 {ev['mag']:.2f}  catalogue PSF flux (detrended)")
        mod = 1 - ev["depth_frac"] * shape; ax[0, 0].plot(th, mod + np.nanmedian(L["r"][j[0]][shape <= 0]), "r-", lw=1)
    ax[0, 0].set_xlabel("hours"); ax[0, 0].set_ylabel("relative flux")
    for r, col in ((1.5, "C0"), (3.0, "C1"), (5.0, "C2")):
        ax[0, 1].plot(th[idx], phot[r] / out[f"base_r{r}"], ".", color=col, ms=4, label=f"r={r} pix: depth {out[f'depth_r{r}']:.3f} ({out[f'snr_r{r}']:.0f} sigma)")
    ax[0, 1].legend(fontsize=7); ax[0, 1].set_title("aperture photometry on cal-image cutouts"); ax[0, 1].set_xlabel("hours")
    lo = max(0, ev["t1"] - 3 * max(ev["T14"], 10)); hi = min(ne, ev["t4"] + 3 * max(ev["T14"], 10))
    zm = (idx >= lo) & (idx <= hi)
    ax[0, 2].plot(th[idx][zm], phot[3.0][zm] / out["base_r3.0"], "C1.", ms=5)
    if len(j): ax[0, 2].plot(th[int(lo):int(hi)], 1 + L["r"][j[0]][int(lo):int(hi)], "k.", ms=2, alpha=.5)
    ax[0, 2].set_title("zoom (black: catalogue, orange: pixels r=3)"); ax[0, 2].set_xlabel("hours")
    if D is not None:
        for a_, I, tt in ((ax[1, 0], Iout, "median out of dip"), (ax[1, 1], Iin, "median in dip"), (ax[1, 2], D, f"out - in; offset {out['diff_off_pix']:.2f} pix")):
            v = np.nanpercentile(np.abs(I), 99.5); im = a_.imshow(I, origin="lower", cmap="gray" if I is not D else "RdBu_r", vmin=-v if I is D else 0, vmax=v)
            a_.plot(HALF, HALF, "c+", ms=14); a_.set_title(tt)
            if len(nbt):
                a_.plot(HALF + (xr[nb] - xr[row]) * 1.0, HALF + (yr[nb] - yr[row]) * 1.0, "yo", mfc="none", ms=8)
    fig.tight_layout(); fig.savefig(os.path.join(VET, f"vet_{tag}.png"), dpi=80); plt.close(fig)
    if len(nbt): nbt.to_csv(os.path.join(VET, f"nb_{tag}.csv"), index=False)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", required=True); ap.add_argument("--label", default="cand")
    ap.add_argument("--nin", type=int, default=70); ap.add_argument("--nout", type=int, default=70)
    ap.add_argument("--threads", type=int, default=8); ap.add_argument("--max", type=int, default=50)
    a = ap.parse_args()
    os.makedirs(VET, exist_ok=True)
    L = pd.read_csv(a.list).head(a.max); rows = []
    for _, ev in L.iterrows():
        try:
            o = vet_one(ev.to_dict(), a.nin, a.nout, a.threads)
        except Exception as e:      # noqa
            o = dict(det=ev["det"], date=ev["date"], sid=ev["sid"], error=repr(e)[:200])
        o["label"] = a.label; rows.append(o); print(o, flush=True)
        pd.DataFrame(rows).to_csv(os.path.join(VET, f"vet_summary_{a.label}.csv"), index=False)
