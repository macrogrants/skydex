import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = f"{ROOT}/work/muse_wdbulge/results"; SCR = f"{ROOT}/work/muse_wdbulge/scratch_pix"
sys.path.insert(0, os.path.join(ROOT, "code/muse_wdbulge")); sys.path.insert(0, os.path.join(ROOT, "code"))
import numpy as np, pandas as pd
import calio, s3util
os.makedirs(SCR, exist_ok=True)
def aper(img, x, y, r):
    xi, yi = int(round(x)), int(round(y))
    if xi - r < 13 or yi - r < 13 or xi + r >= img.shape[1] - 13 or yi + r >= img.shape[0] - 13:
        return np.nan, np.nan, np.nan, np.nan
    big = img[yi-12:yi+13, xi-12:xi+13]
    border = np.concatenate([big[:3].ravel(), big[-3:].ravel(), big[:, :3].ravel(), big[:, -3:].ravel()])
    bg = float(np.nanmedian(border))
    yy, xx = np.mgrid[yi-r:yi+r+1, xi-r:xi+r+1]; box = img[yi-r:yi+r+1, xi-r:xi+r+1] - bg
    flux = float(np.nansum(box)); peak = float(np.nanmax(box))
    w = np.clip(np.nan_to_num(box), 0, None)
    if w.sum() > 0:
        cx = float((w * xx).sum() / w.sum()); cy = float((w * yy).sum() / w.sum())
    else:
        cx, cy = np.nan, np.nan
    return flux, peak, cx, cy
def base_of(expname):
    parts = str(expname).split("_")
    return "_".join(parts[:2]) if len(parts) >= 2 else str(expname)
# sample: brightest 6 Tier-A per subfield + Gaia-supported unique (P2)
samples = []
p1 = pd.read_parquet(f"{OUT}/passers_p1.parquet")
b1 = p1[p1.tier == "A"].sort_values("m158").head(6).copy(); b1["kind"] = "brightest_tierA_demo"; b1["sub"] = "P1"
samples.append(b1)
p2g = pd.read_parquet(f"{OUT}/passers_gaia_p2.parquet")
sup = p2g[p2g.gaia_support].drop_duplicates("gaia_source_id").copy(); sup["kind"] = "gaia_supported"; sup["sub"] = "P2"
samples.append(sup)
b2 = p2g[(p2g.tier == "A") & (~p2g.gaia_support)].sort_values("m184").head(6).copy(); b2["kind"] = "brightest_tierA_demo"; b2["sub"] = "P2"
samples.append(b2)
S = pd.concat(samples, ignore_index=True)
print(f"pixel sample n={len(S)} kinds={S["kind"].value_counts().to_dict()} subs={S["sub"].value_counts().to_dict()}", flush=True)
fullexp = pd.read_csv(f"{ROOT}/data/index/exposures_1054.csv").sort_values("mjd_mid").reset_index(drop=True)
exp_index = {str(e): i for i, e in enumerate(fullexp.exp)}
rows = []
for _, s in S.iterrows():
    sub = str(s["sub"])
    if sub == "P1":
        expfull = str(s.exp158); filt = "f158"; x = float(s.x158); y = float(s.y158); mref = float(s.m158)
        clean = pd.read_parquet(f"{OUT}/clean_p1.parquet", columns=["m158", "nn158", "x158", "y158", "exp158", "det"])
        cmag = clean.m158.values; cx = clean.x158.values; cy = clean.y158.values; cexp = clean.exp158.values; cdet = clean.det.values; cnn = clean.nn158.values
    else:
        expfull = str(s.exp184); filt = "f184"; x = float(s.x184); y = float(s.y184); mref = float(s.m184)
        clean = pd.read_parquet(f"{OUT}/clean_p2.parquet", columns=["m184", "nn184", "x184", "y184", "exp184", "det"])
        cmag = clean.m184.values; cx = clean.x184.values; cy = clean.y184.values; cexp = clean.exp184.values; cdet = clean.det.values; cnn = clean.nn184.values
    det = expfull.split("_")[-2] if False else str(s.det)
    base = base_of(expfull)
    rec = dict(sub=sub, kind=str(s["kind"]), ra=float(s.ra), dec=float(s.dec), C1=float(s.C1), mref=mref,
               tier=str(s.tier), exp=base, det=det, filt=filt, x=x, y=y)
    l2key = f"roman/public/1054/L2/{base}_{det}_{filt}_cal.asdf"
    try:
        arr, meta = calio.read_cal(l2key, names=("data", "dq"), nchunk=4)
        img = arr["data"].astype(np.float64) * meta["njy_per_pix"]
        f2, _, _, _ = aper(img, x, y, 2); f4, pk, cxv, cyv = aper(img, x, y, 4); f6, _, _, _ = aper(img, x, y, 6)
        rec.update(pixel_f2=f2, pixel_f4=f4, pixel_f6=f6, pixel_peak=pk,
                   centroid_off_px=float(np.hypot(cxv-x, cyv-y)) if np.isfinite(cxv) else np.nan,
                   growth=float(f6/f2) if f2 and np.isfinite(f2) and f2 != 0 else np.nan)
        sel = np.isfinite(cmag) & (cmag >= 19) & (cmag <= 22.5) & (cexp == expfull) & (cdet == det) & (cnn >= 2.0)
        idxs = np.nonzero(sel)[0]
        order = idxs[np.argsort(cmag[idxs])][:40]
        ratios = []
        for j in order:
            if np.hypot(cx[j]-x, cy[j]-y) < 40: continue
            cf2, _, _, _ = aper(img, float(cx[j]), float(cy[j]), 2); cf6, _, _, _ = aper(img, float(cx[j]), float(cy[j]), 6)
            if np.isfinite(cf2) and cf2 > 0 and np.isfinite(cf6): ratios.append(cf6/cf2)
            if len(ratios) >= 5: break
        rec["growth_stars_median"] = float(np.median(ratios)) if ratios else np.nan
        rec["growth_stars_n"] = len(ratios)
        rec["growth_ratio_to_stars"] = rec["growth"]/rec["growth_stars_median"] if rec.get("growth_stars_median") else np.nan
        xi, yi = int(round(x)), int(round(y)); big = img[yi-12:yi+13, xi-12:xi+13].copy(); big[8:17, 8:17] = np.nan
        rec["second_peak_flux"] = float(np.nanmax(big)) if np.isfinite(big).any() else np.nan
        rec["status"] = "ok"
    except Exception as e:
        rec["status"] = f"PIXEL FAILED {type(e).__name__}: {e}"
    # latent predecessors: previous 2 exposures on same detector (any filter), L4 cats
    try:
        k0 = exp_index.get(base, -1)
        est = 0.0; latinfo = []
        if k0 > 0:
            for back in (1, 2):
                pr = fullexp.iloc[k0-back]
                pbase = str(pr.exp); pfilt = str(pr.filt).lower()
                dest = f"{SCR}/pred_cat.parquet"
                try:
                    s3util.get(f"roman/public/1054/L4/{pbase}_{det}_{pfilt}_cat.parquet", dest)
                    cat = pd.read_parquet(dest, columns=["x_psf", "y_psf", "psf_flux"])
                    dd = np.hypot(cat.x_psf.values-x, cat.y_psf.values-y)
                    near = np.isfinite(dd) & (dd < 6)
                    fb = float(np.nanmax(cat.psf_flux.values[near])) if near.any() else 0.0
                except Exception:
                    fb = np.nan
                finally:
                    if os.path.exists(dest): os.remove(dest)
                latinfo.append(f"back{back}:{pbase} {pfilt} brightest6px={fb}")
                if np.isfinite(fb):
                    est += (1.2e-4 * fb) if back == 1 else (0.19 * 1.2e-4 * fb)
            rec["latent_est_njy"] = float(est); rec["latent_info"] = "; ".join(latinfo)
            f4 = rec.get("pixel_f4", np.nan)
            rec["latent_frac"] = float(est/f4) if f4 and np.isfinite(f4) and f4 != 0 else np.nan
        else:
            rec["latent_info"] = "no predecessor index"; rec["latent_frac"] = np.nan
    except Exception as e:
        rec["latent_info"] = f"LATENT FAILED {type(e).__name__}: {e}"; rec["latent_frac"] = np.nan
    rows.append(rec)
    print(f" {sub} {rec[chr(107)+chr(105)+chr(110)+chr(100)]} ra={float(s.ra):.5f} mref={mref:.2f} growth={rec.get(chr(103)+chr(114)+chr(111)+chr(119)+chr(116)+chr(104))} stars={rec.get(chr(103)+chr(114)+chr(111)+chr(119)+chr(116)+chr(104)+chr(95)+chr(115)+chr(116)+chr(97)+chr(114)+chr(115)+chr(95)+chr(109)+chr(101)+chr(100)+chr(105)+chr(97)+chr(110))} ratio={rec.get(chr(103)+chr(114)+chr(111)+chr(119)+chr(116)+chr(104)+chr(104)+chr(95)+chr(114)+chr(97)+chr(116)+chr(105)+chr(111)+chr(95)+chr(116)+chr(111)+chr(95)+chr(115)+chr(116)+chr(97)+chr(114)+chr(115))} centoff={rec.get(chr(99)+chr(101)+chr(110)+chr(116)+chr(114)+chr(111)+chr(105)+chr(100)+chr(95)+chr(111)+chr(102)+chr(102)+chr(95)+chr(112)+chr(120))} latent_frac={rec.get(chr(108)+chr(97)+chr(116)+chr(101)+chr(110)+chr(116)+chr(95)+chr(102)+chr(114)+chr(97)+chr(99))} status={rec.get(chr(115)+chr(116)+chr(97)+chr(116)+chr(117)+chr(115))}", flush=True)
R = pd.DataFrame(rows); R.to_csv(f"{OUT}/pixel_vetting.csv", index=False)
print("DONE06 rows", len(R), flush=True)
