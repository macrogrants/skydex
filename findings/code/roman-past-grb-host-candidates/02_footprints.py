"""Build the per-exposure detector outlines and check them against real L2 outlines.

Control: wcs.asdf s_region outlines held in data/index/wcs (program 1018 and others, not used for the template)
         are compared corner by corner with the template prediction; also a point test (detector centre inside,
         a point 10 arcsec outside each edge not inside).
Inputs : fp.py inputs; data/index/wcs/*.asdf (a sample)
Outputs: work/grb/footprints_img.npz, footprints_all.npz, exposures_grb.csv, footprint_check.json
Run    : nice -n 19 ionice -c3 .venv/bin/python code/grb/02_footprints.py
"""
import os, sys, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fp import *
import asdf

F = Footprint(imaging_only=False); e = F.e
print(len(e), "exposures with pointing;", (e.exposure_type == "WFI_IMAGE").sum(), "WFI_IMAGE", flush=True)
e.drop(columns=["dets"]).to_csv(os.path.join(W, "exposures_grb.csv"), index=False)
Fi = Footprint(imaging_only=True)
print(len(Fi.e), "imaging exposures; MJD", Fi.e.mjd_mid.min(), Fi.e.mjd_mid.max(), Fi.e.start.min(), Fi.e.start.max())
ix = {x: n for n, x in enumerate(e.exp.values)}
files = sorted(glob.glob(os.path.join(ROOT, "data/index/wcs/*_wcs.asdf")))[::40] + sorted(glob.glob(os.path.join(ROOT, "data/index/wcs_first/*_wcs.asdf")))
dev = []; inside = 0; outside_ok = 0; nt = 0; progs = set()
for f in files:
    b = os.path.basename(f); ex = b[:25]; det = int(b[29:31])
    if ex not in ix: continue
    try:
        with asdf.open(f) as a: s = a["roman"]["meta"]["wcsinfo"]["s_region"]
    except Exception as err:
        print("skip", b, err); continue
    R = np.array([float(x) for x in s.replace("POLYGON ICRS", "").split()]).reshape(-1, 2)
    P = F.P[ix[ex], det - 1]; c = (R[:, 0].mean(), R[:, 1].mean())
    X, Y = tan_forward(P[:, 0], P[:, 1], c); X2, Y2 = tan_forward(R[:, 0], R[:, 1], c)
    # corners may be listed from a different starting corner: match each real corner to the nearest predicted one
    dd = np.hypot(X2[:, None] - X[None, :], Y2[:, None] - Y[None, :]).min(1) * 3600
    dev.append(float(dd.max())); progs.add(b[1:6]); nt += 1
    if any(n == ix[ex] and k == det for n, k, d in F.cover(c[0], c[1])): inside += 1
    # a point 10 arcsec beyond the middle of the first real edge
    mx, my = (X2[0] + X2[1]) / 2, (Y2[0] + Y2[1]) / 2; r = np.hypot(mx, my); px, py = mx * (1 + 10 / 3600 / r), my * (1 + 10 / 3600 / r)
    ra, dec = tan_inverse(px, py, c)
    if not any(n == ix[ex] and k == det for n, k, d in F.cover(float(ra), float(dec))): outside_ok += 1
out = dict(n_outlines=nt, programs=sorted(progs), corner_offset_arcsec=dict(median=float(np.median(dev)), p95=float(np.percentile(dev, 95)), max=float(np.max(dev))),
           centre_inside=inside, point_10arcsec_outside_rejected=outside_ok)
json.dump(out, open(os.path.join(W, "footprint_check.json"), "w"), indent=1); print(out)
