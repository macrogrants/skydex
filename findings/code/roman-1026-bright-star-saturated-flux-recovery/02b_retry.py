import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, time
import numpy as np, pandas as pd
sys.path.insert(0, "code/muse_1026brightflux")
import calcut
from growthlib import growth_curve, dq_counts

RES = "work/muse_1026brightflux/results"
STAMPS = "work/muse_1026brightflux/stamps"
EXP = "r0102601001001001001_0001"


def cal_key(det):
    return f"roman/public/1026/L2/{EXP}_wfi{int(det):02d}_f146_cal.asdf"


def measure(det, xc, yc, half, radii, ann):
    cu = calcut.fetch_cutout(None, None, float(xc), float(yc), half=half, key=cal_key(det))
    data = cu["data"].astype(float) * cu["njy_per_dn"]; dq = cu["dq"]
    px, py = float(xc) - cu["x0"], float(yc) - cu["y0"]
    bkg, fluxes, valid = growth_curve(data, px, py, radii, ann[0], ann[1])
    sat04, _ = dq_counts(dq, px, py, 3.6649); sat08, _ = dq_counts(dq, px, py, 7.3298)
    _, dnu_max = dq_counts(dq, px, py, max(radii))
    yy, xx = np.mgrid[0:data.shape[0], 0:data.shape[1]]
    peak20 = float(np.nanmax(data[np.hypot(xx - px, yy - py) <= 20]))
    return dict(cu=cu, data=data, dq=dq, px=px, py=py, bkg=bkg, fluxes=fluxes, valid=valid,
                sat04=sat04, sat08=sat08, dnu_max=dnu_max, peak20=peak20)


L = pd.read_csv(os.path.join(RES, "l2_growth.csv"), dtype={"source_id": str})
g = pd.read_csv(os.path.join(RES, "gaia_matched.csv"), dtype={"source_id": str}).set_index("source_id")
RAD_BM = [2, 4, 7.33, 12, 20, 30, 45, 65, 85]
failed = L[L.status != "ok"]
print("retrying", len(failed), "failed rows", flush=True)
newrows = []
for _, fr in failed.iterrows():
    sid = str(fr.source_id); kind = fr["sample"]; r = g.loc[sid]
    if float(r.cat_sep_arcsec) <= 2.0:
        det = int(r.cat_det); xc = float(r.cat_x); yc = float(r.cat_y); csrc = "catalogue"
    else:
        det = int(r.wcs_det); xc = float(r.wcs_x); yc = float(r.wcs_y); csrc = "poly_wcs"
    m = measure(det, xc, yc, 90, RAD_BM, (70, 85))
    row = dict(source_id=sid, sample=kind, status="ok_retry02b", det=det, centroid_source=csrc,
               G=float(r.phot_g_mean_mag), bp_rp=float(r.bp_rp), ra_p=float(r.ra_p), dec_p=float(r.dec_p),
               cat_sep=float(r.cat_sep_arcsec), x=xc, y=yc, isolated=bool(r.isolated),
               nn1_sep=float(r.nn1_sep), nn1_G=float(r.nn1_G), iso_viol_8as=bool(r.iso_viol_8as),
               cat_psf_flux=float(r.cat_psf_flux), cat_aper08=float(r.cat_aper08), cat_aper16=float(r.cat_aper16),
               cat_image_flags=float(r.cat_image_flags) if np.isfinite(r.cat_image_flags) else np.nan,
               bkg=m["bkg"], dq_sat_04=m["sat04"], dq_sat_08=m["sat08"], dq_dnu_rmax=m["dnu_max"],
               peak20=m["peak20"], edge_min=float(min(xc, yc, 4087 - xc, 4087 - yc)))
    for rad in RAD_BM:
        row[f"F_r{rad:g}"] = float(m["fluxes"].get(float(rad), np.nan))
        row[f"valid_r{rad:g}"] = float(m["valid"].get(float(rad), np.nan))
    newrows.append(row)
    if kind == "B":
        np.savez_compressed(os.path.join(STAMPS, f"B_{sid}.npz"), data=m["data"].astype("f4"), dq=m["dq"],
                            x0=m["cu"]["x0"], y0=m["cu"]["y0"], px=m["px"], py=m["py"], det=det, xc=xc, yc=yc)
    print("retried ok", sid, kind, "F30", row["F_r30"], flush=True)

# shifted controls for a retried B star
SH = pd.read_csv(os.path.join(RES, "l2_shifted_controls.csv"), dtype={"source_id": str})
extra = []
for row in newrows:
    if row["sample"] != "B": continue
    for lab, dy in (("yp182", 182), ("ym182", -182)):
        xs, ys = row["x"], row["y"] + dy
        if not (45 <= xs <= 4043 and 45 <= ys <= 4043): continue
        m = measure(int(row["det"]), xs, ys, 40, [30], (25, 38))
        extra.append(dict(source_id=row["source_id"], shift=lab, det=int(row["det"]),
                          F_r30=float(m["fluxes"].get(30.0, np.nan)), bkg=m["bkg"], dq_sat_08=m["sat08"]))
SH = pd.concat([SH, pd.DataFrame(extra)], ignore_index=True) if extra else SH

drop_ids = set(failed.source_id.astype(str))
L2 = pd.concat([L[~L.source_id.astype(str).isin(drop_ids)], pd.DataFrame(newrows)], ignore_index=True)
L2.to_csv(os.path.join(RES, "l2_growth.csv"), index=False)
SH.to_csv(os.path.join(RES, "l2_shifted_controls.csv"), index=False)
print("02b DONE; B ok =", int(((L2["sample"] == "B") & L2.status.str.startswith("ok")).sum()),
      "M ok =", int(((L2["sample"] == "M") & L2.status.str.startswith("ok")).sum()), flush=True)
