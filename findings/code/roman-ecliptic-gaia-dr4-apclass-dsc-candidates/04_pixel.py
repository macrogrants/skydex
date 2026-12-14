import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Pixel vetting. Det-table/L2-key/latent-screen logic adapted verbatim from
# muse_gaiadr4eclipticxp 08_pixel.py (credited there to muse_gaiadr4ecliptic
# 07b_pixels.py); measure/wedge adapted from muse_bulgeapclass 04_pixel.py.
# Fetch is full _cal.asdf via code/s3util.get, deleted after use (bulge pattern).
import numpy as np, pandas as pd, pathlib, sys
sys.path.insert(0, "code"); sys.path.insert(0, "code/muse_gaiadr4eclipticapclass")
import s3util
from aplib import OUT
OUT.mkdir(parents=True, exist_ok=True)
SRC = pathlib.Path("work/muse_gaiadr4ecliptic")
H = pd.read_csv(OUT / "headline_candidates.csv", dtype={"gaia_source_id": str})
H = H[H.outside_prior == True].copy()  # noqa: E712
parts = []
for tier_name, cap in [("HIGH-QSO", 15), ("HIGH-GALAXY", 15)]:
    q = H[H.tier == tier_name].copy()
    q["p_tier"] = np.where(q.tier.values == "HIGH-QSO", q.pq.values, q.pg.values)
    q = q.sort_values(["p_tier", "gaia_sep", "gaia_source_id"], ascending=[False, True, True]).head(cap)
    parts.append(q)
P = pd.concat(parts, ignore_index=True) if parts else H.iloc[0:0]
P.to_csv(OUT / "pixel_set.csv", index=False)
print("pixel set", len(P), P.tier.value_counts().to_dict() if len(P) else {}, flush=True)
PX = 0.11; HALF = 45
def measure(arr):
    yy, xx = np.mgrid[0:arr.shape[0], 0:arr.shape[1]]; dx, dy = xx - HALF, yy - HALF; r = np.hypot(dx, dy) * PX
    sk = np.nanmedian(arr[(r > 1.4) & (r < 2.2)]); s = arr.astype("f8") - sk
    def ap(rr): return float(np.nansum(s[r <= rr]))
    f02, f04 = ap(0.2), ap(0.4)
    m = (r <= 0.3) & (s > 0)
    off = float(np.hypot(float(np.nansum(xx[m] * s[m]) / np.nansum(s[m])) - HALF,
                         float(np.nansum(yy[m] * s[m]) / np.nansum(s[m])) - HALF) * PX) if m.sum() > 3 and np.nansum(s[m]) > 0 else np.inf
    return dict(growth=(f04 / f02 if f02 else np.nan), centroid_off_arcsec=off, sky=float(sk), f04=f04)
def wedge_toward(arr, xb, yb):
    yy, xx = np.mgrid[0:arr.shape[0], 0:arr.shape[1]]; dx, dy = xx - HALF, yy - HALF; r = np.hypot(dx, dy); ang = np.arctan2(dy, dx); ta = np.arctan2(yb - HALF, xb - HALF)
    def wedge(a0):
        d = np.abs((ang - a0 + np.pi) % (2 * np.pi) - np.pi); m = (r >= 3) & (r <= 15) & (d < 0.35); return float(np.nanmean(arr[m])) if m.any() else np.nan
    return wedge(ta), wedge(ta + np.pi)
cache = {}
def get_det(field):
    if field in cache: return cache[field]
    if field.startswith("s1020"):
        det = pd.read_parquet(f"work/ucd/{field}/det.parquet"); exps = pd.read_csv(f"work/ucd/{field}/exposures.csv"); cache[field] = (det, exps, "lab")
    elif field == "1083_303":
        det = pd.read_parquet(f"{SRC}/det303.parquet"); exps = pd.read_csv(f"{SRC}/exposures303_chosen.csv"); cache[field] = (det, exps, "rid")
    elif field == "1083_orion":
        det = pd.read_parquet("work/irvar/master/orion_det.parquet")
        z = np.load("work/irvar/master/orion_wcsfit.npz", allow_pickle=True)
        exps = pd.DataFrame(dict(fi=np.arange(len(z["fname"])), fname=z["fname"].astype(str), filt=z["filt"].astype(str), mjd=z["mjd"]))
        cache[field] = (det, exps, "cid")
    else: cache[field] = (pd.DataFrame(), pd.DataFrame(), None)
    return cache[field]
def best_det_row(field, rid):
    det, exps, labcol = get_det(field)
    if len(det) == 0 or labcol is None: return None
    g = det[det[labcol] == rid]
    if len(g) == 0: return None
    if "sn" in g: g = g.assign(_sn=g.sn.values)
    else: g = g.assign(_sn=(g.psf_flux.values / np.where(g.psf_flux_err.values > 0, g.psf_flux_err.values, np.nan)))
    r = g.sort_values("_sn", ascending=False).iloc[0]
    return r, det, exps, labcol
def l2_key(field, r, exps):
    if field.startswith("s1020"):
        er = exps[exps.ie == int(r.ie)]
        if len(er) == 0: return None, None, None
        er = er.iloc[0]; exp = str(er.exp); filt = str(er.filt).lower()
        return f"roman/public/1020/L2/{exp}_wfi{int(r.det):02d}_{filt}_cal.asdf", float(r.x_psf), float(r.y_psf)
    if field == "1083_303":
        return f"roman/public/1083/L2/{r.exp}_wfi{int(r.det):02d}_{str(r.filt).lower()}_cal.asdf", float(r.x_psf), float(r.y_psf)
    if field == "1083_orion":
        er = exps[exps.fi == int(r.fi)]
        if len(er) == 0: return None, None, None
        return f"roman/public/1083/L2/{str(er.iloc[0].fname)}_cal.asdf", float(r.x_psf), float(r.y_psf)
    return None, None, None
def same_exp_rows(field, r, det, exps):
    if field.startswith("s1020"): return det[(det.ie == int(r.ie)) & (det.det == int(r.det))]
    if field == "1083_303": return det[(det.exp == r.exp) & (det.det == int(r.det))]
    if field == "1083_orion": return det[det.fi == int(r.fi)]
    return det.iloc[0:0]
def latent_screen(field, rid, r, det, exps):
    try:
        cand_flux = float(r.psf_flux); xc = float(r.x_psf); yc = float(r.y_psf); est = 0.0; detail = ""
        if field.startswith("s1020"):
            exps_s = exps.sort_values("mjd").reset_index(drop=True); order = list(exps_s.ie.values); pos = order.index(int(r.ie)); detnum = int(r.det)
            for back, fac in [(1, 1.0), (2, 0.19)]:
                if pos - back < 0: continue
                sub = det[(det.ie == order[pos - back]) & (det.det == detnum)]
                if len(sub) == 0: continue
                dd = np.hypot(sub.x_psf.values - xc, sub.y_psf.values - yc); j = np.argmin(dd)
                if dd[j] <= 6.0: est += fac * 1.2e-4 * float(sub.psf_flux.values[j]); detail += f"back{back}:dist{dd[j]:.1f}px flux{float(sub.psf_flux.values[j]):.3g} "
        elif field == "1083_303":
            exps_s = exps.sort_values("mjd") if "mjd" in exps else exps; order = list(exps_s.exp.values); pos = order.index(str(r.exp)); detnum = int(r.det)
            for back, fac in [(1, 1.0), (2, 0.19)]:
                if pos - back < 0: continue
                sub = det[(det.exp == order[pos - back]) & (det.det == detnum)]
                if len(sub) == 0: continue
                dd = np.hypot(sub.x_psf.values - xc, sub.y_psf.values - yc); j = np.argmin(dd)
                if dd[j] <= 6.0: est += fac * 1.2e-4 * float(sub.psf_flux.values[j]); detail += f"back{back}:dist{dd[j]:.1f}px flux{float(sub.psf_flux.values[j]):.3g} "
        elif field == "1083_orion":
            er = exps[exps.fi == int(r.fi)]
            if len(er) == 0: return "not checked: fi not in wcsfit"
            fname = str(er.iloc[0].fname); mjd0 = float(er.iloc[0].mjd); detname = fname.split("_wfi")[1][:2]
            ex2 = exps.copy(); ex2["detname"] = ex2.fname.str.split("_wfi")[1].str[:2]
            cand = ex2[(ex2.detname == detname) & (ex2.mjd < mjd0)].sort_values("mjd")
            for back, (_, erow) in enumerate(cand.tail(2).iterrows(), start=1):
                fac = 1.0 if back == 1 else 0.19; sub = det[det.fi == int(erow.fi)]
                if len(sub) == 0: continue
                dd = np.hypot(sub.x_psf.values - xc, sub.y_psf.values - yc); j = np.argmin(dd)
                if dd[j] <= 6.0: est += fac * 1.2e-4 * float(sub.psf_flux.values[j]); detail += f"back{back}mjd{mjd0-float(erow.mjd):.2f}d dist{dd[j]:.1f}px flux{float(sub.psf_flux.values[j]):.3g} "
        else: return "not checked: field not handled"
        if cand_flux > 0 and est >= 0.20 * cand_flux: return f"LATENT-SUSPECT est{est:.3g} vs flux{cand_flux:.3g} ({detail})"
        return f"pass est{est:.3g} vs flux{cand_flux:.3g} ({detail})"
    except Exception as e:
        return f"not checked: {e!r}"
def fetch_array(key):
    dest = OUT / "tmp_cal.asdf"
    try:
        try: dest.unlink()
        except Exception: pass
        s3util.get(key, str(dest))
        import asdf
        with asdf.open(dest) as af:
            arr = np.asarray(af["roman"]["data"]).astype("f8")
        return arr
    finally:
        try: dest.unlink()
        except Exception: pass
def cutout(arr, xc, yc):
    xi, yi = int(round(xc)), int(round(yc))
    if yi - HALF < 0 or xi - HALF < 0 or yi + HALF >= arr.shape[0] or xi + HALF >= arr.shape[1]:
        return None
    return arr[yi - HALF:yi + HALF + 1, xi - HALF:xi + HALF + 1]
rows = []; stamps = {}
_prev = OUT / "pixel_verdicts.csv"
if _prev.exists():
    try:
        rows = pd.read_csv(_prev, dtype={"gaia_source_id": str}).to_dict("records")
        print(f"resume: {len(rows)} prior verdicts", flush=True)
    except Exception: rows = []
_done = {str(r.get("gaia_source_id")) for r in rows}
for _, cand in P.iterrows():
    sid = str(cand.gaia_source_id)
    if sid in _done: continue
    rec = dict(field=str(cand.field), group=str(cand.group), rid=int(cand.rid), ra=float(cand.ra), dec=float(cand.dec),
               gaia_source_id=sid, tier=str(cand.tier), ps=float(cand.ps), pg=float(cand.pg), pq=float(cand.pq),
               gaia_sep=float(cand.gaia_sep), phot_g=float(cand.gaia_phot_g_mean_mag), bp_rp=float(cand.gaia_bp_rp),
               m_f158=float(cand.m_f158), nn_d=float(cand.nn_d), stratum=str(cand.stratum),
               pixel_pass=False, pixel_status="PIXEL_NOT_CHECKED", latent="not checked")
    got = None
    try: got = best_det_row(str(cand.field), int(cand.rid))
    except Exception as e: rec["latent"] = f"not checked: det load {e!r}"
    if got is None:
        print(sid, "no det row", flush=True); rows.append(rec); pd.DataFrame(rows).to_csv(_prev, index=False); continue
    r, det, exps, labcol = got
    key, xc, yc = l2_key(str(cand.field), r, exps)
    rec["latent"] = latent_screen(str(cand.field), int(cand.rid), r, det, exps)
    if key is None:
        print(sid, "no L2 key", flush=True); rows.append(rec); pd.DataFrame(rows).to_csv(_prev, index=False); continue
    rec["l2_key"] = key
    try:
        arr = fetch_array(key)
        cut = cutout(arr, xc, yc)
        if cut is None or np.isfinite(cut).sum() < 1000: raise IOError("stamp mostly non-finite/out of bounds")
    except Exception as e:
        rec["pixel_status"] = f"PIXEL_NOT_CHECKED fetch failed {e!r}"; rows.append(rec)
        pd.DataFrame(rows).to_csv(_prev, index=False); print(sid, "fetch fail", e, flush=True); continue
    stamps[sid] = cut.copy()
    mm = measure(cut)
    same = same_exp_rows(str(cand.field), r, det, exps)
    fl = same.psf_flux.values.astype(float); xs = same.x_psf.values.astype(float); ys = same.y_psf.values.astype(float)
    dpx = np.hypot(xs - xc, ys - yc); order = np.argsort(-np.where(np.isfinite(fl), fl, -np.inf))
    gstar = np.nan; starinfo = None; ctrl_tried = 0
    for k in order[:80]:
        if 200 < dpx[k] < 2000:
            c2 = cutout(arr, float(xs[k]), float(ys[k]))
            if c2 is None: continue
            ctrl_tried += 1
            m2 = measure(c2)
            # Amendment A1: skip saturated/unmeasurable control stars (non-finite
            # growth/centroid); PASS thresholds unchanged.
            if np.isfinite(m2["growth"]) and np.isfinite(m2["centroid_off_arcsec"]):
                gstar = m2["growth"]; starinfo = (float(xs[k]), float(ys[k]), float(fl[k])); break
    nb = np.where((dpx <= 11) & (dpx > 4.5) & (fl > abs(float(r.psf_flux)) / 6.3))[0]
    p3 = True
    if len(nb):
        k = nb[np.argmax(fl[nb])]
        wt, wo = wedge_toward(cut, HALF + float(xs[k] - xc), HALF + float(ys[k] - yc))
        if np.isfinite(wt) and np.isfinite(wo) and wt > 3 * max(abs(wo), 1e-12) and wt > 0: p3 = False
    growth_ok = np.isfinite(gstar) and np.isfinite(mm["growth"]) and mm["growth"] >= 0.60 * gstar
    if cand.tier == "HIGH-QSO":
        growth_ok = growth_ok and (mm["growth"] <= 1.30 * gstar)
    latent_ok = isinstance(rec["latent"], str) and rec["latent"].startswith("pass")
    rec.update(pixel_status="MEASURED", ctrl_tried=int(ctrl_tried), growth=float(mm["growth"]),
               growth_star=float(gstar) if np.isfinite(gstar) else np.nan,
               growth_ratio=(float(mm["growth"] / gstar) if np.isfinite(gstar) and gstar else np.nan),
               centroid_off_arcsec=float(mm["centroid_off_arcsec"]), f04=float(mm["f04"]),
               nospike=bool(p3), n_bright_neighbours=int(len(nb)))
    rec["pixel_pass"] = bool(growth_ok and p3 and len(nb) == 0 and mm["centroid_off_arcsec"] <= 0.30 and latent_ok)
    rows.append(rec); pd.DataFrame(rows).to_csv(_prev, index=False)
    print(sid, cand.tier, rec["pixel_pass"], f"g={mm['growth']:.2f}/{gstar:.2f} off={mm['centroid_off_arcsec']:.2f} latent={str(rec['latent'])[:40]}", flush=True)
R = pd.DataFrame(rows); R.to_csv(OUT / "pixel_verdicts.csv", index=False)
if stamps:
    d = {f"s{i:02d}_{sid}": st for i, (sid, st) in enumerate(stamps.items())}
    d["labels"] = np.array(list(stamps.keys()))
    np.savez_compressed(OUT / "pixel_stamps.npz", **d)
print(R.groupby(["tier", "pixel_pass"]).size().to_string() if len(R) else "none", flush=True)
print("DONE04", flush=True)
