"""Cutouts for the Skydex draft from the stamps kept in work/bulge2/deep (06_forced.py with FORCED_KEEP=1): 512 x 512 px
WebP, 20.48 arcsec, north up, east left, the target at the centre, no markers.

 lead (B2_30_25_33433)   F213 on the four dates (one exposure each; 09-15/16 is the less smeared one) on one stretch,
                         the F213 difference 10-19/20 minus 09-29/30 (date stacks, aligned on comparison stars),
                         F062 on the two dates on one stretch
 three other objects     F213 on 10-07/08 and 10-19/20 on one stretch each
Pixel values: DN/s scaled to the zero point of the filter's ensemble (06_forced.py), target-local sky subtracted,
resampled by cubic spline to 0.04 arcsec.  Stretch: asinh((v - lo) / soft) between lo and hi, shared by all dates of
one object and filter (values in cutouts.json); the difference image is linear and symmetric about zero.
Usage: 26_assets.py <outdir>"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json, importlib, numpy as np, pandas as pd
from scipy.ndimage import map_coordinates
from PIL import Image
from astropy.time import Time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
DP = importlib.import_module("24_deep")
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); S = 0.04; N = 512; CEN = (N - 1) / 2
OBJ = {"B2_30_25_33433": (267.812356, -29.004034), "BR_13_38_2311": (265.844783, -27.770732), "BR_17_42_6951": (266.253102, -27.391424), "BR_11_33_1755": (265.604014, -28.259239)}


def resample(o, k, shift=(0.0, 0.0)):
    img = o.f["img"][k].astype(float); J = o.f["jac"][k]; xs = float(o.f["xs"][k][0]); ys = float(o.f["ys"][k][0])
    img = np.where(np.isfinite(img), img, np.nanmedian(img)) - float(o.f["sky"][k][0])
    ii, jj = np.mgrid[0:N, 0:N]; dE = (CEN - jj) * S + shift[0]; dN = (CEN - ii) * S + shift[1]
    Ji = np.linalg.inv(J); dx = Ji[0, 0] * dE + Ji[0, 1] * dN; dy = Ji[1, 0] * dE + Ji[1, 1] * dN
    yy = ys + dy; xx = xs + dx
    out = map_coordinates(img, [yy, xx], order=3, mode="constant", cval=0.0)
    out[(yy < 0) | (xx < 0) | (yy > img.shape[0] - 1) | (xx > img.shape[1] - 1)] = np.nan
    pa = float(np.degrees(np.arctan2(J[0, 1], J[1, 1])))               # position angle (east of north) of the detector y axis
    return out * 10 ** (0.4 * (o.zp[k] if np.isfinite(o.zp[k]) else 0.0)), pa


def save(arr, lo, hi, soft, name, linear=False):
    a = np.where(np.isfinite(arr), arr, lo)
    v = (a - lo) / (hi - lo) if linear else np.arcsinh((a - lo) / soft) / np.arcsinh((hi - lo) / soft)
    im = Image.fromarray((np.clip(v, 0, 1) * 255).astype(np.uint8), mode="L"); p = os.path.join(OUT, name)
    for q in (82, 70, 55):
        im.save(p, "WEBP", quality=q)
        if os.path.getsize(p) < 150000:
            break
    return os.path.getsize(p)


def pick(o, filt, ep):
    kk = [k for k in range(len(o.filt)) if o.filt[k] == filt and o.ep[k] == ep]
    if not kk:
        return None
    if ep == "E1":                                   # least smeared exposure = smallest zero-point loss
        return min(kk, key=lambda k: o.zp[k] if np.isfinite(o.zp[k]) else 9)
    P = pd.read_csv(os.path.join(WORK, "deep", o.tid + "_psf.csv"))  # prefer an exposure without flagged pixels in the core
    return min(kk, key=lambda k: (P.n_flagged_px_core[k], k))


meta = dict(note="one L2 exposure per panel unless stated; the target is at the centre; no markers drawn; north up, east left", size_px=N, fov_arcsec=N * S, arcsec_per_px=S, native_pixel_arcsec=0.11,
            program=1054, cutouts=[])
for tid, (ra, dec) in OBJ.items():
    o = DP.Obj(tid); lead = tid == "B2_30_25_33433"
    sets = [("F213", ["E1", "E2", "E3", "E5"]), ("F062", ["E3", "E5"])] if lead else [("F213", ["E3", "E5"])]
    for filt, eps in sets:
        ims = {}
        for ep in eps:
            k = pick(o, filt, ep)
            if k is not None:
                ims[ep] = (k,) + resample(o, k)
        ref = ims[eps[-1]][1] if lead else ims[max(ims, key=lambda e: np.nanmax(ims[e][1][236:276, 236:276]))][1]
        pk = float(np.nanmax(ref[236:276, 236:276])); core = ref[np.isfinite(ref)]
        lo = float(np.nanpercentile(core, 10)); hi = (0.9 if filt == "F213" else 1.0) * pk; soft = 0.03 * (hi - lo)
        for ep, (k, im, pa) in ims.items():
            nm = f"{'lead' if lead else tid.lower()}_{filt.lower()}_{Time(o.mjd[k], format='mjd').iso[:10]}.webp"     # UT date of the exposure
            b = save(im, lo, hi, soft, nm)
            meta["cutouts"].append(dict(file=nm, object=tid, ra_deg=ra, dec_deg=dec, filter=filt, utc_mid=Time(o.mjd[k], format="mjd").iso[:16], mjd=round(float(o.mjd[k]), 4), exposure=str(o.X.exp[k]), detector=str(o.X.det[k]),
                                        detector_y_axis_pa_deg=round(pa, 1), stretch="asinh, shared by the dates of this object and filter", stretch_min=lo, stretch_max=hi, stretch_soft=soft,
                                        units="DN/s on the ensemble zero point of the filter, local sky subtracted", bytes=b))
    if lead:                                         # difference image from date stacks, aligned with the common offsets of the comparison stars
        D = pd.read_csv(os.path.join(WORK, "deep", tid + "_diff.csv")); d = D[(D.filt == "F213") & (D.pair == "E2->E5")].iloc[0]
        def stack(ep, sh):
            kk = [k for k in range(len(o.filt)) if o.filt[k] == "F213" and o.ep[k] == ep]; R = [resample(o, k, sh)[0] for k in kk]
            return (np.median(R, 0) if len(R) >= 3 else np.mean(R, 0)), kk
        A, ka = stack("E2", (d.common_offset_a_dE, d.common_offset_a_dN)); B, kb = stack("E5", (d.common_offset_b_dE, d.common_offset_b_dN))
        Df = B - A; pk = float(np.nanmax(Df[236:276, 236:276])); b = save(Df, -0.6 * pk, 0.6 * pk, 1.0, "lead_f213_difference_10-19_minus_09-30.webp", linear=True)
        meta["cutouts"].append(dict(file="lead_f213_difference_10-19_minus_09-30.webp", object=tid, ra_deg=ra, dec_deg=dec, filter="F213", what="stack of 2026-10-19/20 (1 exposure) minus stack of 2026-09-29/30 (median of 5 exposures), each shifted by the "
                                    "median centroid offset of its comparison stars; mid-grey = no change, white = brighter on 10-19/20", exposures_b=[str(o.X.exp[k]) for k in kb], exposures_a=[str(o.X.exp[k]) for k in ka],
                                    stretch="linear, symmetric", stretch_min=-0.6 * pk, stretch_max=0.6 * pk, units="DN/s on the ensemble zero point", bytes=b))
json.dump(meta, open(os.path.join(OUT, "cutouts.json"), "w"), indent=1)
for c in meta["cutouts"]:
    print(c["file"], c["bytes"], c.get("utc_mid", ""), c.get("detector", ""))
