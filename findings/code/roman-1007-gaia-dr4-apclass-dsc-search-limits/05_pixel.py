import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Pixel vetting adapted from muse_gaiadr41007xp 08_pixel.py (F146 best
# detection, L2 fetch/delete, growth/centroid/neighbour/wedge);
# PASS rule is the frozen rule in work/muse_gaiadr41007apclass/RULES.md.
import numpy as np, pandas as pd, pathlib, sys
sys.path.insert(0, "code"); sys.path.insert(0, "code/muse_gaiadr41007apclass")
import s3util
from aplib import OUT
OUT.mkdir(parents=True, exist_ok=True)
H = pd.read_csv(OUT / "headline_candidates.csv", dtype={"gaia_source_id": str})
H = H[H.outside_prior == True].copy()  # noqa: E712
parts = []
for tier_name, cap in [("HIGH-QSO", 15), ("HIGH-GALAXY", 15)]:
    q = H[H.tier == tier_name].copy()
    q["p_tier"] = np.where(q.tier.values == "HIGH-QSO", q.pq.values, q.pg.values)
    q = q.sort_values(["p_tier", "gaia_sep", "gaia_source_id"], ascending=[False, True, True]).head(cap)
    parts.append(q)
P = pd.concat(parts, ignore_index=True) if parts else H.head(0).copy()
P.to_csv(OUT / "pixel_set.csv", index=False)
print("pixel set", len(P), P.tier.value_counts().to_dict() if len(P) else {}, flush=True)
PX = 0.11
def measure(arr, x, y):
    xi, yi = int(round(x)), int(round(y)); R = 45
    if yi - R < 0 or xi - R < 0 or yi + R >= arr.shape[0] or xi + R >= arr.shape[1]:
        return dict(growth=np.nan, centroid_off_arcsec=np.inf, sky=np.nan, f04=np.nan)
    sub = arr[yi - R:yi + R + 1, xi - R:xi + R + 1].astype("f8")
    yy, xx = np.mgrid[0:sub.shape[0], 0:sub.shape[1]]; r = np.hypot(xx - R, yy - R) * PX
    sk = np.nanmedian(sub[(r > 1.4) & (r < 2.2)]); s = sub - sk
    def ap(rr): return float(np.nansum(s[r <= rr]))
    f02, f04 = ap(0.2), ap(0.4)
    m = (r <= 0.3) & (s > 0)
    off = float(np.hypot(float(np.nansum(xx[m] * s[m]) / np.nansum(s[m])) - R,
                         float(np.nansum(yy[m] * s[m]) / np.nansum(s[m])) - R) * PX) if m.sum() > 3 and np.nansum(s[m]) > 0 else np.inf
    return dict(growth=(f04 / f02 if f02 else np.nan), centroid_off_arcsec=off, sky=sk, f04=f04)
def wedge_toward(arr, x, y, xb, yb):
    xi, yi = int(round(x)), int(round(y)); R = 20
    if yi - R < 0 or xi - R < 0 or yi + R >= arr.shape[0] or xi + R >= arr.shape[1]: return np.nan, np.nan
    sub = arr[yi - R:yi + R + 1, xi - R:xi + R + 1].astype("f8")
    yy, xx = np.mgrid[0:sub.shape[0], 0:sub.shape[1]]; dx, dy = xx - R, yy - R; r = np.hypot(dx, dy)
    ang = np.arctan2(dy, dx); ta = np.arctan2(yb - y, xb - x)
    def wedge(a0):
        d = np.abs((ang - a0 + np.pi) % (2 * np.pi) - np.pi); m = (r >= 3) & (r <= 15) & (d < 0.35)
        return float(np.nanmean(sub[m])) if m.any() else np.nan
    return wedge(ta), wedge(ta + np.pi)
try:
    DET = pd.read_parquet("work/muse_1007orphan/det_1007.parquet")
    print("det cache", len(DET), flush=True)
except Exception as e:
    DET = None; print("det cache unavailable", e, flush=True)
rows = []; stamps = []
for _, cand in P.iterrows():
    rec = dict(gaia_source_id=str(cand.gaia_source_id), tier=cand.tier, ra=float(cand.ra), dec=float(cand.dec),
               stratum=cand.stratum, ps=float(cand.ps), pg=float(cand.pg), pq=float(cand.pq),
               gaia_sep=float(cand.gaia_sep), phot_g=float(cand.gaia_phot_g_mean_mag), bp_rp=float(cand.gaia_bp_rp),
               ref_F146=float(cand.mag), nn_arcsec=float(cand.nn_arcsec), pixel_pass=False, pixel_status="PIXEL_NOT_CHECKED")
    exp = str(cand.best_exp); det = int(cand.best_det); x = float(cand.best_x); y = float(cand.best_y)
    stem = f"{exp}_wfi{det:02d}_f146"
    dest = OUT / f"tmp_{stem}_cal.asdf"
    try:
        s3util.get(f"roman/public/1007/L2/{stem}_cal.asdf", str(dest))
        import asdf
        with asdf.open(dest) as af: arr = np.asarray(af["roman"]["data"]).astype("f8")
    except Exception as e:
        print(cand.gaia_source_id, "L2 fetch fail", stem, e, flush=True); rows.append(rec)
        pd.DataFrame(rows).to_csv(OUT / "pixel_verdicts.csv", index=False); continue
    finally:
        try: dest.unlink()
        except Exception: pass
    xi, yi = int(round(x)), int(round(y)); R = 30
    if 0 <= yi - R and 0 <= xi - R and yi + R < arr.shape[0] and xi + R < arr.shape[1]:
        stamps.append((str(cand.gaia_source_id), cand.tier, arr[yi - R:yi + R + 1, xi - R:xi + R + 1].copy()))
    mm = measure(arr, x, y)
    rec.update(pixel_status="MEASURED", best_exp=exp, best_det=det, growth=mm["growth"],
               centroid_off_arcsec=mm["centroid_off_arcsec"], f04=mm["f04"])
    gstar = np.nan; nb = np.array([], dtype=int)
    if DET is not None:
        dd = DET[(DET.exp == exp) & (DET.det == det)]
        if len(dd):
            dpx = np.hypot(dd.x.values - x, dd.y.values - y); mags = dd.mag.values.astype(float)
            for k in np.argsort(mags):
                if 200 < dpx[k] < 2000:
                    gstar = measure(arr, float(dd.x.values[k]), float(dd.y.values[k]))["growth"]; break
            nb = np.where((dpx <= 11) & (dpx > 4.5) & (mags < float(cand.mag) + 2.0))[0]
            rec["n_neighbour_candidates"] = int(len(nb))
    rec["growth_star"] = gstar
    rec["growth_ratio"] = (mm["growth"] / gstar if gstar and np.isfinite(gstar) else np.nan)
    if DET is None or len(nb) == 0 and DET is not None and (DET.exp == exp).sum() == 0:
        # neighbour test unavailable for this exposure: fail closed as NOT CHECKED
        rec["pixel_status"] = "PIXEL_NOT_CHECKED_NO_DETCACHE"
        rows.append(rec); pd.DataFrame(rows).to_csv(OUT / "pixel_verdicts.csv", index=False); continue
    p3 = True
    if len(nb):
        dd = DET[(DET.exp == exp) & (DET.det == det)]
        k = nb[np.argmin(dd.mag.values.astype(float)[nb])]
        wt, wo = wedge_toward(arr, x, y, float(dd.x.values[k]), float(dd.y.values[k]))
        rec["wedge_toward"] = wt; rec["wedge_opp"] = wo
        if np.isfinite(wt) and np.isfinite(wo) and wt > 3 * max(abs(wo), 1e-12) and wt > 0: p3 = False
    rec["nospike"] = bool(p3); rec["noneighb_faint"] = bool(len(nb) == 0)
    growth_ok = np.isfinite(gstar) and np.isfinite(mm["growth"]) and mm["growth"] >= 0.60 * gstar
    if cand.tier == "HIGH-QSO":
        growth_ok = growth_ok and (mm["growth"] <= 1.30 * gstar)
    rec["pixel_pass"] = bool(growth_ok and p3 and len(nb) == 0 and mm["centroid_off_arcsec"] <= 0.30)
    rows.append(rec)
    pd.DataFrame(rows).to_csv(OUT / "pixel_verdicts.csv", index=False)
    print(rec["gaia_source_id"], cand.tier, rec["pixel_pass"], f"g={mm['growth']:.2f}/{gstar:.2f} off={mm['centroid_off_arcsec']:.2f} nb={len(nb)}", flush=True)
R = pd.DataFrame(rows); R.to_csv(OUT / "pixel_verdicts.csv", index=False)
if stamps:
    np.savez_compressed(OUT / "pixel_stamps.npz", **{f"s{i:02d}_{sid}": st for i, (sid, t, st) in enumerate(stamps)},
                        labels=np.array([sid for sid, t, st in stamps]))
print(R.groupby(["tier", "pixel_pass"]).size().to_string() if len(R) else "none", flush=True)
print("DONE05", flush=True)
