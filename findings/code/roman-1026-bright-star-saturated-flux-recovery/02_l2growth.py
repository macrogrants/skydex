import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import json, sys, time
import numpy as np, pandas as pd
sys.path.insert(0, "code/muse_1026brightflux")
import calcut
from growthlib import growth_curve, dq_counts

ROOT = os.getcwd()
OUT = os.path.join(ROOT, "work/muse_1026brightflux")
RES = os.path.join(OUT, "results"); STAMPS = os.path.join(OUT, "stamps")
os.makedirs(RES, exist_ok=True); os.makedirs(STAMPS, exist_ok=True)
t0 = time.time()
EXP = "r0102601001001001001_0001"


def cal_key(det):
    return f"roman/public/1026/L2/{EXP}_wfi{int(det):02d}_f146_cal.asdf"


def measure(det, xc, yc, half, radii, ann):
    cu = calcut.fetch_cutout(None, None, float(xc), float(yc), half=half, key=cal_key(det))
    data = cu["data"].astype(float) * cu["njy_per_dn"]
    dq = cu["dq"]
    px, py = float(xc) - cu["x0"], float(yc) - cu["y0"]
    bkg, fluxes, valid = growth_curve(data, px, py, radii, ann[0], ann[1])
    sat04, _ = dq_counts(dq, px, py, 3.6649)
    sat08, _ = dq_counts(dq, px, py, 7.3298)
    _, dnu_max = dq_counts(dq, px, py, max(radii))
    yy, xx = np.mgrid[0:data.shape[0], 0:data.shape[1]]
    peak20 = float(np.nanmax(data[np.hypot(xx - px, yy - py) <= 20])) if np.isfinite(data).any() else np.nan
    return dict(cu=cu, data=data, dq=dq, px=px, py=py, bkg=bkg, fluxes=fluxes, valid=valid,
                sat04=sat04, sat08=sat08, dnu_max=dnu_max, peak20=peak20)


g = pd.read_csv(os.path.join(RES, "gaia_matched.csv"), dtype={"source_id": str})
RAD_BM = [2, 4, 7.33, 12, 20, 30, 45, 65, 85]
RAD_C = [2, 4, 7.33, 12, 20, 30]

# Amendment A2: M measured on a stratified subsample (<=60 per G bin, seed 1026)
_rng = np.random.default_rng(1026)
_m_ok = g[(g["sample"] == "M") & (g.in_footprint == True) & (g.isolated == True) & np.isfinite(g.bp_rp)].copy()
_m_idx = []
for _lo, _hi in ((13.0, 14.0), (14.0, 15.0), (15.0, 16.5)):
    _ids = _m_ok[(_m_ok.phot_g_mean_mag >= _lo) & (_m_ok.phot_g_mean_mag < _hi)].index.values.copy()
    _rng.shuffle(_ids); _m_idx.extend(_ids[:60].tolist())
    print(f"M bin {_lo}-{_hi}: eligible {len(_ids)} measuring {min(60, len(_ids))}", flush=True)
print(f"M total in footprint (RULES A2): {int(((g['sample']=='M') & (g.in_footprint==True)).sum())}", flush=True)

sel = []
for _, r in g.iterrows():
    if r["sample"] == "B" and bool(r.in_footprint):
        sel.append((r, "B"))
    elif r.name in _m_idx:
        sel.append((r, "M"))
    elif bool(r.control_subsample):
        sel.append((r, "C"))
print("to measure: B", sum(1 for _, s in sel if s == "B"), "M", sum(1 for _, s in sel if s == "M"),
      "C", sum(1 for _, s in sel if s == "C"), flush=True)

rows = []
for n, (r, kind) in enumerate(sel):
    sid = str(r.source_id)
    matched = float(r.cat_sep_arcsec) <= 2.0
    if matched:
        det = int(r.cat_det); xc = float(r.cat_x); yc = float(r.cat_y); csrc = "catalogue"
    elif r.wcs_det and int(r.wcs_det) > 0:
        det = int(r.wcs_det); xc = float(r.wcs_x); yc = float(r.wcs_y); csrc = "poly_wcs"
    else:
        rows.append(dict(source_id=sid, sample=kind, status="no_centroid"))
        continue
    half = 40 if kind == "C" else 90
    radii = RAD_C if kind == "C" else RAD_BM
    ann = (25, 38) if kind == "C" else (70, 85)
    try:
        m = measure(det, xc, yc, half, radii, ann)
    except Exception as e:
        rows.append(dict(source_id=sid, sample=kind, status=f"fetch_failed:{repr(e)[:120]}"))
        print(n, sid, kind, "FAIL", repr(e)[:120], flush=True)
        continue
    row = dict(source_id=sid, sample=kind, status="ok", det=det, centroid_source=csrc,
               G=float(r.phot_g_mean_mag), bp_rp=float(r.bp_rp), ra_p=float(r.ra_p), dec_p=float(r.dec_p),
               cat_sep=float(r.cat_sep_arcsec), x=xc, y=yc, isolated=bool(r.isolated),
               nn1_sep=float(r.nn1_sep), nn1_G=float(r.nn1_G), iso_viol_8as=bool(r.iso_viol_8as),
               cat_psf_flux=float(r.cat_psf_flux), cat_aper08=float(r.cat_aper08), cat_aper16=float(r.cat_aper16),
               cat_image_flags=float(r.cat_image_flags) if np.isfinite(r.cat_image_flags) else np.nan,
               bkg=m["bkg"], dq_sat_04=m["sat04"], dq_sat_08=m["sat08"], dq_dnu_rmax=m["dnu_max"],
               peak20=m["peak20"], edge_min=float(min(xc, yc, 4087 - xc, 4087 - yc)))
    for rad in radii:
        row[f"F_r{rad:g}"] = float(m["fluxes"].get(float(rad), np.nan))
        row[f"valid_r{rad:g}"] = float(m["valid"].get(float(rad), np.nan))
    rows.append(row)
    if kind == "B":
        np.savez_compressed(os.path.join(STAMPS, f"B_{sid}.npz"),
                            data=m["data"].astype("f4"), dq=m["dq"], x0=m["cu"]["x0"], y0=m["cu"]["y0"],
                            px=m["px"], py=m["py"], det=det, xc=xc, yc=yc)
    if n % 20 == 0 or kind == "B":
        print(n, sid, kind, "det", det, "F30", row.get("F_r30"), "sat08", m["sat08"],
              "t", round(time.time() - t0, 1), flush=True)

# shifted-pixel negative controls for B stars: +-182 px in y (same detector), R30 only
shift_rows = []
b_rows = [r for r in rows if r.get("sample") == "B" and r.get("status") == "ok"]
for r in b_rows:
    for lab, dx, dy in (("yp182", 0, 182), ("ym182", 0, -182)):
        xs, ys = r["x"] + dx, r["y"] + dy
        if not (45 <= xs <= 4043 and 45 <= ys <= 4043):
            continue
        try:
            m = measure(int(r["det"]), xs, ys, 40, [30], (25, 38))
            shift_rows.append(dict(source_id=r["source_id"], shift=lab, det=int(r["det"]),
                                   F_r30=float(m["fluxes"].get(30.0, np.nan)), bkg=m["bkg"],
                                   dq_sat_08=m["sat08"]))
        except Exception as e:
            shift_rows.append(dict(source_id=r["source_id"], shift=lab, det=int(r["det"]),
                                   F_r30=np.nan, bkg=np.nan, dq_sat_08=np.nan,
                                   status=f"fetch_failed:{repr(e)[:100]}"))
    print("shift done", r["source_id"], "t", round(time.time() - t0, 1), flush=True)

pd.DataFrame(rows).to_csv(os.path.join(RES, "l2_growth.csv"), index=False)
pd.DataFrame(shift_rows).to_csv(os.path.join(RES, "l2_shifted_controls.csv"), index=False)
info = dict(n_rows=len(rows), by_sample={k: int(sum(1 for r in rows if r.get("sample") == k and r.get("status") == "ok"))
                                          for k in ("B", "M", "C")},
            n_failed=int(sum(1 for r in rows if r.get("status") != "ok")),
            n_shifted=len(shift_rows), elapsed_s=float(time.time() - t0))
json.dump(info, open(os.path.join(RES, "l2_growth_counts.json"), "w"), indent=1)
print(json.dumps(info, indent=1), flush=True)
print("02 DONE", round(time.time() - t0, 1), flush=True)
