import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Pixel vetting adapted from muse_bulgegaia4xp 08_pixel.py (same F213 cat
# search, L2 fetch/delete, growth/centroid/neighbour measurements);
# PASS rule is the appliance-freeze in work/muse_bulgeapclass/RULES.md.
import glob, numpy as np, pandas as pd, pathlib, sys
sys.path.insert(0, "code"); sys.path.insert(0, "code/muse_bulgeapclass")
import s3util
from aplib import OUT
OUT.mkdir(parents=True, exist_ok=True)
H = pd.read_csv(OUT / "headline_candidates.csv", dtype={"gaia_source_id": str})
H = H[H.outside_prior == True].copy()  # noqa: E712
def rank_key(df):
    p = np.where(df.tier.values == "HIGH-QSO", df.pq.values, df.pg.values)
    return p
parts = []
for tier_name, cap in [("HIGH-QSO", 15), ("HIGH-GALAXY", 15)]:
    q = H[H.tier == tier_name].copy()
    q["p_tier"] = rank_key(q)
    q = q.sort_values(["p_tier", "gaia_sep", "gaia_source_id"], ascending=[False, True, True]).head(cap)
    parts.append(q)
P = pd.concat(parts, ignore_index=True)
P.to_csv(OUT / "pixel_set.csv", index=False)
print("pixel set", len(P), P.tier.value_counts().to_dict(), flush=True)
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
catfiles = sorted(glob.glob("work/bulge/cat/f213/*.npz"))
print("f213 cat files", len(catfiles), flush=True)
rows = []; stamps = []
for _, cand in P.iterrows():
    rec = dict(gaia_source_id=str(cand.gaia_source_id), tier=cand.tier, ra=float(cand.ra), dec=float(cand.dec),
               subfield=int(cand.subfield), stratum=cand.stratum, ps=float(cand.ps), pg=float(cand.pg), pq=float(cand.pq),
               gaia_sep=float(cand.gaia_sep), phot_g=float(cand.gaia_phot_g_mean_mag), bp_rp=float(cand.gaia_bp_rp),
               ref_F213=float(cand.ref_F213), nn_d=float(cand.nn_d), pixel_pass=False, pixel_status="PIXEL_NOT_CHECKED")
    found = None
    for cf in catfiles:
        try: z = np.load(cf)
        except Exception: continue
        ra = z["ra_psf"].astype(float); dec = z["dec_psf"].astype(float)
        if not np.isfinite(ra).any(): continue
        sep = np.hypot((ra - cand.ra) * np.cos(np.radians(cand.dec)), dec - cand.dec) * 3600
        j = int(np.nanargmin(sep))
        if sep[j] < 0.30 and 100 < z["x_psf"][j] < 4000 and 100 < z["y_psf"][j] < 4000:
            found = (cf, z, float(z["x_psf"][j]), float(z["y_psf"][j]), float(sep[j]), j); break
    if found is None:
        print(cand.gaia_source_id, "no cat exposure <0.3as", flush=True); rows.append(rec); continue
    cf, z, x, y, sep400, j = found
    stem = pathlib.Path(cf).stem
    dest = pathlib.Path(f"work/muse_bulgeapclass/tmp_img/bulgeapclass_{stem}_cal.asdf"); dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        s3util.get(f"roman/public/1054/L2/{stem}_cal.asdf", str(dest))
        import asdf
        with asdf.open(dest) as af: arr = np.asarray(af["roman"]["data"]).astype("f8")
    except Exception as e:
        print("L2 fetch fail", stem, e, flush=True); rows.append(rec); continue
    finally:
        try: dest.unlink()
        except Exception: pass
    xi, yi = int(round(x)), int(round(y)); R = 30
    stamps.append((str(cand.gaia_source_id), cand.tier, arr[yi - R:yi + R + 1, xi - R:xi + R + 1].copy()))
    mm = measure(arr, x, y)
    fl = z["aper04_flux"].astype(float); xs = z["x_psf"].astype(float); ys = z["y_psf"].astype(float)
    dpx = np.hypot(xs - x, ys - y); order = np.argsort(-np.where(np.isfinite(fl), fl, -np.inf))
    gstar = np.nan; starinfo = None
    for k in order[:50]:
        if 200 < dpx[k] < 2000 and k != j:
            ms = measure(arr, xs[k], ys[k]); gstar = ms["growth"]; starinfo = (float(xs[k]), float(ys[k]), float(fl[k])); break
    rec.update(pixel_status="MEASURED", cat_file=pathlib.Path(cf).name, cat_sep_arcsec=sep400,
               growth=mm["growth"], growth_star=gstar, growth_ratio=(mm["growth"] / gstar if gstar and np.isfinite(gstar) else np.nan),
               centroid_off_arcsec=mm["centroid_off_arcsec"], f04=mm["f04"])
    nb = np.where((dpx <= 11) & (dpx > 4.5) & (fl > abs(fl[j]) / 6.3))[0]
    p3 = True
    if len(nb):
        k = nb[np.argmax(fl[nb])]; wt, wo = wedge_toward(arr, x, y, xs[k], ys[k])
        if np.isfinite(wt) and np.isfinite(wo) and wt > 3 * max(abs(wo), 1e-12) and wt > 0: p3 = False
    rec["nospike"] = bool(p3); rec["noneighb_faint"] = bool(len(nb) == 0)
    growth_ok = np.isfinite(gstar) and np.isfinite(mm["growth"]) and mm["growth"] >= 0.60 * gstar
    if cand.tier == "HIGH-QSO":
        growth_ok = growth_ok and (mm["growth"] <= 1.30 * gstar)
    rec["pixel_pass"] = bool(growth_ok and p3 and len(nb) == 0 and mm["centroid_off_arcsec"] <= 0.30)
    rows.append(rec)
    pd.DataFrame(rows).to_csv(OUT / "pixel_verdicts.csv", index=False)
    print(rec["gaia_source_id"], cand.tier, rec["pixel_pass"], f"g={mm['growth']:.2f}/{gstar:.2f} off={mm['centroid_off_arcsec']:.2f}", flush=True)
R = pd.DataFrame(rows); R.to_csv(OUT / "pixel_verdicts.csv", index=False)
np.savez_compressed(OUT / "pixel_stamps.npz", **{f"s{i:02d}_{sid}": st for i, (sid, t, st) in enumerate(stamps)},
                    labels=np.array([sid for sid, t, st in stamps]))
print(R.groupby(["tier", "pixel_pass"]).size().to_string() if len(R) else "none", flush=True)
print("DONE04", flush=True)
