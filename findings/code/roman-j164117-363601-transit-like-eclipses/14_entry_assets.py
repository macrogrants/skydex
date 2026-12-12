#!/usr/bin/env python
"""Assets for the draft Skydex entry of the M13 transit-like candidate (wfi12/1850 on 2026-10-02 = wfi15/6072 on
2026-11-04): north-up cutouts (512 x 512 WebP), the light-curve table of both dates and the plot series.

  14_entry_assets.py <out dir>
Inputs: work/exoplanet/vet/m13_wfi15_d1_6072_big.npz (cutouts fetched by 08_pixvet.py), the light-curve tables of
11_characterise.py and the fit of 13_fit_candidate.py.
"""
import os, sys, json
import numpy as np, pandas as pd
from scipy.ndimage import map_coordinates
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from tlib import *

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
FOV = 8.0; NPIX = 512
fit = json.load(open(os.path.join(WORK, "cand", "c1850_fit.json")))


def north_up(det, date, sid, label, t0, D):
    S = load_set("m13", det, date); ref = S["ref"]; t = S["t"]
    i = int(np.flatnonzero(ref.sid.values == sid)[0])
    Z = np.load(os.path.join(WORK, "vet", label + ".npz"))
    data, use, px, py = Z["data"], Z["use"], Z["px"], Z["py"]
    h = data.shape[1] // 2
    # local affine detector (x, y) -> tangent plane (xi east, eta north) in arcsec from neighbours within 400 px
    d2 = (ref.x_psf.values - ref.x_psf.values[i]) ** 2 + (ref.y_psf.values - ref.y_psf.values[i]) ** 2
    nb = np.flatnonzero((d2 < 400 ** 2) & (d2 > 0))
    ra0, dec0 = ref.ra.values[i], ref.dec.values[i]
    xi = (ref.ra.values[nb] - ra0) * np.cos(np.radians(dec0)) * 3600.0; eta = (ref.dec.values[nb] - dec0) * 3600.0
    A = np.c_[ref.x_psf.values[nb] - ref.x_psf.values[i], ref.y_psf.values[nb] - ref.y_psf.values[i]]
    cx, *_ = np.linalg.lstsq(A, xi, rcond=None); cy, *_ = np.linalg.lstsq(A, eta, rcond=None)
    M = np.array([cx, cy]); Mi = np.linalg.inv(M)                 # (dx, dy) = Mi @ (xi, eta)
    scale = np.sqrt(abs(np.linalg.det(M))); print(f"{label}: pixel scale {scale:.4f} arcsec, {len(nb)} reference stars, parity {np.sign(np.linalg.det(M)):+.0f}")
    dt = t[use] - t0
    is_in = np.abs(dt) <= 0.4 * D; is_out = np.abs(dt) > 0.5 * D + 0.1
    yy, xx = np.mgrid[0:data.shape[1], 0:data.shape[2]]
    bk = np.array([np.nanmedian(im[((xx - h) ** 2 + (yy - h) ** 2 > 30 ** 2)]) for im in data])
    sub = data - bk[:, None, None]
    m_out = np.nanmean(sub[is_out], axis=0); m_in = np.nanmean(sub[is_in], axis=0)
    # star position inside the cutout (same for every frame of a stare to < 0.1 px)
    fx = np.mean(px - np.round(px)) + h; fy = np.mean(py - np.round(py)) + h
    s = FOV / NPIX
    r, c = np.mgrid[0:NPIX, 0:NPIX]
    xi_o = (NPIX / 2 - 0.5 - c) * s; eta_o = (NPIX / 2 - 0.5 - r) * s            # east left, north up
    dx = Mi[0, 0] * xi_o + Mi[0, 1] * eta_o; dy = Mi[1, 0] * xi_o + Mi[1, 1] * eta_o
    def rs(im): return map_coordinates(np.nan_to_num(im), [fy + dy, fx + dx], order=3, mode="constant", cval=0.0)
    return rs(m_out), rs(m_in), rs(m_out - m_in), int(is_in.sum()), int(is_out.sum()), scale


def save(im, vmin, vmax, name):
    a = np.clip((im - vmin) / (vmax - vmin), 0, 1)
    for q in (90, 82, 70):
        Image.fromarray((255 * a).astype("u1")).save(os.path.join(OUT, name), "WEBP", quality=q)
        if os.path.getsize(os.path.join(OUT, name)) < 150000: break
    return dict(file=name, bytes=os.path.getsize(os.path.join(OUT, name)), quality=q, stretch_min_nJy_per_pix=float(vmin), stretch_max_nJy_per_pix=float(vmax))


t0 = fit["t0_h"]; T14 = fit["T14_h"]
o, i_, d, nin, nout, scale = north_up("wfi15", 1, 6072, "m13_wfi15_d1_6072_big", t0[1], T14)
vmax = float(np.percentile(o, 99.9)); vmin = -0.03 * vmax
dmax = float(np.abs(d[NPIX // 2 - 40:NPIX // 2 + 40, NPIX // 2 - 40:NPIX // 2 + 40]).max()) * 1.3
meta = dict(target="M13 program 1055, wfi15 star 6072 (2026-11-04) = wfi12 star 1850 (2026-10-02)", ra=250.322290, dec=36.600407, field_of_view_arcsec=FOV, pixels=NPIX,
            arcsec_per_output_pixel=FOV / NPIX, orientation="north up, east left", filter="F146", program=1055, native_pixel_arcsec=scale,
            note="resampled from the detector frame with a cubic spline using a local affine fit to the catalogue positions; staring visit of 2026-11-04/05, no dither",
            images=[])
meta["images"].append(dict(save(o, vmin, vmax, "direct_out_of_transit.webp"), description=f"mean of {nout} exposures outside the event within 1.5 h of it"))
meta["images"].append(dict(save(i_, vmin, vmax, "direct_in_transit.webp"), description=f"mean of {nin} exposures within 0.4 x the event duration of mid-event; same stretch"))
meta["images"].append(dict(save(d, -dmax, dmax, "difference_out_minus_in.webp"), description="out-of-event mean minus in-event mean; white = light missing during the event; mid-grey = zero"))
json.dump(meta, open(os.path.join(OUT, "assets.json"), "w"), indent=1)
print(json.dumps(meta["images"], indent=1))

# ---- light-curve table and plot series
rows = []; series = []
for date, f, lab, colr in ((0, "m13_wfi12_d0_1850_lc.csv", "2026-10-02 (dithered visit, detector 12)", "#2563eb"), (1, "m13_wfi15_d1_6072_other_lc.csv", "2026-11-04 (staring visit, detector 15)", "#dc2626")):
    L = pd.read_csv(os.path.join(WORK, "cand", f))
    oot = np.abs(L.t_h - t0[date]) > 0.8
    base = np.nanmedian(L.r_ap02[oot]); sig = 1.4826 * np.nanmedian(np.abs(L.r_ap02[oot] - base))
    L["date"] = "2026-10-02" if date == 0 else "2026-11-04/05"
    L["hours_from_mid_event"] = L.t_h - t0[date]
    L["bjd_tdb_mid_event"] = fit["t0_bjd_tdb"][date]
    L["flux_rel_ap02"] = L.r_ap02 - base; L["flux_rel_psf"] = L.r_psf - np.nanmedian(L.r_psf[oot]); L["flux_rel_ap04"] = L.r_ap04 - np.nanmedian(L.r_ap04[oot])
    L["err_ap02"] = sig
    rows.append(L[["date", "mjd_mid", "t_h", "hours_from_mid_event", "flux_rel_ap02", "err_ap02", "flux_rel_psf", "flux_rel_ap04", "dx", "dy"]])
    w = (np.abs(L.hours_from_mid_event) < 3.0) & np.isfinite(L.flux_rel_ap02)
    series.append(dict(label=lab, color=colr, style="points", points=[[round(float(a), 4), round(float(b), 5), round(float(sig), 5)] for a, b in zip(L.hours_from_mid_event[w], L.flux_rel_ap02[w])]))
T = pd.concat(rows)
T.to_csv(os.path.join(OUT, "lightcurve.csv"), index=False, float_format="%.6g")
# binned (both dates together, 6-minute bins)
allp = np.array([p for s_ in series for p in s_["points"]])
edges = np.arange(-3.0, 3.001, 0.1); bp = []
for a, b in zip(edges[:-1], edges[1:]):
    m = (allp[:, 0] >= a) & (allp[:, 0] < b)
    if m.sum() >= 4: bp.append([round(float(0.5 * (a + b)), 3), round(float(allp[m, 1].mean()), 5), round(float(allp[m, 1].std() / np.sqrt(m.sum())), 5)])
series.append(dict(label="both dates, 6-minute means", color="#111827", style="points", points=bp))
json.dump(series, open(os.path.join(OUT, "plot_series.json"), "w"))
print("light curve rows", len(T), "series points", [len(s_["points"]) for s_ in series])
