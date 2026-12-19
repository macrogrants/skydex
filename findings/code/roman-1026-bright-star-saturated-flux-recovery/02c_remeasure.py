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
t0 = time.time()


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


# per-detector quadratic sky->pixel polynomial (same as 00_gaia.py)
CAT = pd.read_parquet(os.path.join(RES, "catalogue_1026.parquet"))
poly = {}
for det, sub in CAT.groupby("det"):
    ra0 = float(np.nanmedian(sub.ra_psf.values.astype(float))); dec0 = float(np.nanmedian(sub.dec_psf.values.astype(float)))
    u = (sub.ra_psf.values.astype(float) - ra0) * np.cos(np.radians(dec0)); v = sub.dec_psf.values.astype(float) - dec0
    A = np.c_[np.ones(len(sub)), u, v, u * u, u * v, v * v]
    sel = (np.isfinite(sub.x_psf.values.astype(float)) & np.isfinite(sub.y_psf.values.astype(float))
           & np.isfinite(sub.ra_psf.values.astype(float)) & np.isfinite(sub.dec_psf.values.astype(float)))
    cx_, *_ = np.linalg.lstsq(A[sel], sub.x_psf.values.astype(float)[sel], rcond=None)
    cy_, *_ = np.linalg.lstsq(A[sel], sub.y_psf.values.astype(float)[sel], rcond=None)
    poly[int(det)] = (ra0, dec0, cx_, cy_)


def sky_to_pixel(ra, dec):
    best = None
    for det, (ra0, dec0, cx_, cy_) in poly.items():
        u = (ra - ra0) * np.cos(np.radians(dec0)); v = dec - dec0
        A = np.array([1, u, v, u * u, u * v, v * v])
        x = float(A @ cx_); y = float(A @ cy_)
        if 0 <= x < 4088 and 0 <= y < 4088:
            edge = min(x, y, 4087 - x, 4087 - y)
            if best is None or edge > best[0]:
                best = (edge, det, x, y)
    if best is None: return 0, np.nan, np.nan
    return best[1], best[2], best[3]


g = pd.read_csv(os.path.join(RES, "gaia_matched.csv"), dtype={"source_id": str})
L = pd.read_csv(os.path.join(RES, "l2_growth.csv"), dtype={"source_id": str})

# Amendment A2 M subsample (replicate 02_l2growth.py selection exactly)
_rng = np.random.default_rng(1026)
_m_ok = g[(g["sample"] == "M") & (g.in_footprint == True) & (g.isolated == True) & np.isfinite(g.bp_rp)].copy()
_m_idx = []
for _lo, _hi in ((13.0, 14.0), (14.0, 15.0), (15.0, 16.5)):
    _ids = _m_ok[(_m_ok.phot_g_mean_mag >= _lo) & (_m_ok.phot_g_mean_mag < _hi)].index.values.copy()
    _rng.shuffle(_ids); _m_idx.extend(_ids[:60].tolist())
_m_set = set(_m_idx)
# indices in the 02 selection were row positions in g (0-based RangeIndex after read_csv) - same here.

sel = []
for idx, r in g.iterrows():
    if r["sample"] == "B" and bool(r.in_footprint):
        sel.append((idx, r, "B"))
    elif idx in _m_set:
        sel.append((idx, r, "M"))
print("re-measure targets B", sum(1 for _, _, s in sel if s == "B"),
      "M", sum(1 for _, _, s in sel if s == "M"), flush=True)

RAD = [2, 4, 7.33, 12, 20, 30, 45, 65, 85]
newrows = []
for n, (idx, r, kind) in enumerate(sel):
    sid = str(r.source_id)
    det, xc, yc = sky_to_pixel(float(r.ra_p), float(r.dec_p))
    if det == 0:
        newrows.append(dict(source_id=sid, sample=kind, status="no_poly_pixel")); continue
    # catalogue-centroid offset for the record
    if float(r.cat_sep_arcsec) <= 2.0:
        off = float(np.hypot(xc - float(r.cat_x), yc - float(r.cat_y)))
    else:
        off = np.nan
    try:
        m = measure(det, xc, yc, 90, RAD, (70, 85))
    except Exception as e:
        newrows.append(dict(source_id=sid, sample=kind, status=f"fetch_failed:{repr(e)[:100]}"))
        print(n, sid, kind, "FAIL", repr(e)[:100], flush=True); continue
    row = dict(source_id=sid, sample=kind, status="ok_poly02c", det=det, centroid_source="gaia_poly",
               poly_offset_px=off,
               G=float(r.phot_g_mean_mag), bp_rp=float(r.bp_rp), ra_p=float(r.ra_p), dec_p=float(r.dec_p),
               cat_sep=float(r.cat_sep_arcsec), x=xc, y=yc, isolated=bool(r.isolated),
               nn1_sep=float(r.nn1_sep), nn1_G=float(r.nn1_G), iso_viol_8as=bool(r.iso_viol_8as),
               cat_psf_flux=float(r.cat_psf_flux), cat_aper08=float(r.cat_aper08), cat_aper16=float(r.cat_aper16),
               cat_image_flags=float(r.cat_image_flags) if np.isfinite(r.cat_image_flags) else np.nan,
               bkg=m["bkg"], dq_sat_04=m["sat04"], dq_sat_08=m["sat08"], dq_dnu_rmax=m["dnu_max"],
               peak20=m["peak20"], edge_min=float(min(xc, yc, 4087 - xc, 4087 - yc)))
    for rad in RAD:
        row[f"F_r{rad:g}"] = float(m["fluxes"].get(float(rad), np.nan))
        row[f"valid_r{rad:g}"] = float(m["valid"].get(float(rad), np.nan))
    newrows.append(row)
    if kind == "B":
        np.savez_compressed(os.path.join(STAMPS, f"B_{sid}.npz"), data=m["data"].astype("f4"), dq=m["dq"],
                            x0=m["cu"]["x0"], y0=m["cu"]["y0"], px=m["px"], py=m["py"], det=det, xc=xc, yc=yc)
    if n % 20 == 0 or kind == "B":
        print(n, sid, kind, "det", det, "off_px", round(off, 1) if np.isfinite(off) else off,
              "F30", row.get("F_r30"), "sat08", m["sat08"], "t", round(time.time() - t0, 1), flush=True)

# shifted controls for re-measured B
shift_rows = []
for row in newrows:
    if row.get("sample") != "B" or not str(row.get("status", "")).startswith("ok"): continue
    for lab, dy in (("yp182", 182), ("ym182", -182)):
        xs, ys = row["x"], row["y"] + dy
        if not (45 <= xs <= 4043 and 45 <= ys <= 4043): continue
        try:
            m = measure(int(row["det"]), xs, ys, 40, [30], (25, 38))
            shift_rows.append(dict(source_id=row["source_id"], shift=lab, det=int(row["det"]),
                                   F_r30=float(m["fluxes"].get(30.0, np.nan)), bkg=m["bkg"], dq_sat_08=m["sat08"]))
        except Exception as e:
            shift_rows.append(dict(source_id=row["source_id"], shift=lab, det=int(row["det"]),
                                   F_r30=np.nan, bkg=np.nan, dq_sat_08=np.nan, status=f"fetch_failed:{repr(e)[:80]}"))

keep = L[L["sample"] == "C"].copy()
out = pd.concat([keep, pd.DataFrame(newrows)], ignore_index=True)
out.to_csv(os.path.join(RES, "l2_growth.csv"), index=False)
pd.DataFrame(shift_rows).to_csv(os.path.join(RES, "l2_shifted_controls.csv"), index=False)
info = dict(n_B_ok=int(((out["sample"] == "B") & out.status.str.startswith("ok")).sum()),
            n_M_ok=int(((out["sample"] == "M") & out.status.str.startswith("ok")).sum()),
            n_C_kept=int(len(keep)), n_shifted=len(shift_rows), elapsed_s=float(time.time() - t0))
import json
json.dump(info, open(os.path.join(RES, "remeasure_counts.json"), "w"), indent=1)
print(json.dumps(info, indent=1), flush=True)
print("02c DONE", round(time.time() - t0, 1), flush=True)
