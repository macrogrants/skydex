#!/usr/bin/env python
"""Channel B step 6b: is a dip tied to the star or to fixed detector pixels?  (date A of program 1018: the roll drifts,
stars move across pixels, and unflagged pixel defects are known to produce 1-2 h dips.)

Uses the cutouts saved by b06_vet.py.  A star model is built from the out-of-dip frames (each shifted to the star
centre, median).  For every in-dip frame the model is shifted back to the star's position, scaled to the out-of-dip
flux and subtracted; the position of the largest flux deficit (most negative 3x3 box sum within 4 pix of the star)
is recorded in DETECTOR coordinates and in STAR-centred coordinates.  A deficit that stays on the same detector
pixel while the star moves is a detector artefact; a real dimming of the star gives a deficit centred on the star
(offset near 0) that moves with it.
  b06b_fixedpix.py list.csv label
Output: vet/fixedpix_{label}.csv
"""
import os, sys, warnings, importlib.util
import numpy as np, pandas as pd
warnings.simplefilter("ignore")
from scipy.ndimage import shift as ndshift, uniform_filter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "code", "lmc"))
from lcsearch import *       # noqa
spec = importlib.util.spec_from_file_location("diplib", os.path.join(HERE, "b01_diplib.py"))
dl = importlib.util.module_from_spec(spec); spec.loader.exec_module(dl)
VET = os.path.join(ROOT, "work", "dyson", "chanB", "vet"); HALF = 12

L = pd.read_csv(sys.argv[1]); label = sys.argv[2]; rows = []
for _, ev in L.iterrows():
    det, date, sid = ev["det"], int(ev["date"]), int(ev["sid"]); tag = f"{det}_d{date}_{sid}"
    f = os.path.join(VET, f"cut_{tag}.npz")
    if not os.path.exists(f): continue
    c = dict(np.load(f, allow_pickle=True))
    S = load_set(det, date); ref, inf = S["ref"], S["inf"]; ne = len(inf); ti = np.arange(ne, dtype="f8")
    row = int(ref[ref.sid == sid].index[0]); X, Y = star_xy(ref, inf, np.array([row])); X, Y = X[0], Y[0]
    idx = c["idx"]; data = c["data"].astype("f8") * c["zp"][:, None, None]; n = len(idx)
    ok = np.isfinite(data).all((1, 2)) & np.isfinite(c["zp"])
    sh = dl.trap_shape(ti, ev["t1"], ev["d_in"], ev["d_flat"], ev["d_eg"])[idx]
    cx = X[idx] - c["x0"]; cy = Y[idx] - c["y0"]
    yy, xx = np.mgrid[0:2 * HALF + 1, 0:2 * HALF + 1]
    sky = np.array([np.median(data[k][(np.hypot(xx - cx[k], yy - cy[k]) > 8) & (np.hypot(xx - cx[k], yy - cy[k]) < 11.5)]) if ok[k] else np.nan for k in range(n)])
    gout = ok & (sh <= 0); gin = ok & (sh >= 0.5)
    if gout.sum() < 8 or gin.sum() < 3: continue
    al = np.array([ndshift(data[k] - sky[k], (HALF - cy[k], HALF - cx[k]), order=3, mode="nearest") for k in np.where(gout)[0]])
    model = np.median(al, 0)
    detx, dety, offx, offy, defi = [], [], [], [], []
    for k in np.where(gin)[0]:
        m = ndshift(model, (cy[k] - HALF, cx[k] - HALF), order=3, mode="nearest")
        res = data[k] - sky[k] - m
        b = uniform_filter(res, 3) * 9.0
        near = np.hypot(xx - cx[k], yy - cy[k]) <= 4
        b[~near] = np.inf
        j = np.unravel_index(np.argmin(b), b.shape)
        detx.append(c["x0"][k] + j[1]); dety.append(c["y0"][k] + j[0]); offx.append(j[1] - cx[k]); offy.append(j[0] - cy[k]); defi.append(-b[j])
    detx, dety, offx, offy = map(np.array, (detx, dety, offx, offy))
    mad = lambda a: 1.4826 * np.median(np.abs(a - np.median(a)))
    starmove = float(np.hypot(np.ptp(X[idx][gin]), np.ptp(Y[idx][gin])))
    o = dict(det=det, date=date, sid=sid, n_in=int(gin.sum()), star_motion_in_dip_pix=starmove,
             deficit_det_scatter_pix=float(np.hypot(mad(detx), mad(dety))), deficit_star_scatter_pix=float(np.hypot(mad(offx), mad(offy))),
             deficit_median_offset_from_star_pix=float(np.hypot(np.median(offx), np.median(offy))),
             det_x_mode=int(np.bincount((detx - detx.min()).astype(int)).argmax() + detx.min()), det_y_mode=int(np.bincount((dety - dety.min()).astype(int)).argmax() + dety.min()),
             frac_frames_on_modal_pixel=float(np.mean((np.abs(detx - np.median(detx)) <= 1) & (np.abs(dety - np.median(dety)) <= 1))),
             frac_frames_within1pix_of_star=float(np.mean(np.hypot(offx, offy) <= 1.5)))
    o["verdict"] = ("fixed detector pixels" if (starmove > 2 and o["frac_frames_on_modal_pixel"] >= 0.6 and o["frac_frames_within1pix_of_star"] < 0.6)
                    else ("follows the star" if o["frac_frames_within1pix_of_star"] >= 0.6 else "unclear"))
    rows.append(o); print(o, flush=True)
pd.DataFrame(rows).to_csv(os.path.join(VET, f"fixedpix_{label}.csv"), index=False)
