import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Amendment A1 retry: re-measure the 6 quantitative pixel failures on the F158 L3 coadd
# nearest t0_f158 (muse_photoz l3key method). Identical measurements/verdicts as 02_pixels.py.
import sys, glob, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, "code/muse_galsizesz"); import l3io
exec(open("code/muse_galsizesz/02_pixels.py").read().split("rows = []")[0].split('A = pd.read_csv')[0])

S = pd.read_parquet("work/muse_photoz/sample_photoz.parquet").set_index("sid")
R = pd.read_csv("work/muse_galsizesz/pixel_results.csv")
fails = R[R.verdict_quant.str.startswith("FAIL")].copy()
print("retry targets", len(fails), flush=True)
meta = pd.concat([pd.read_csv(f, dtype={"visit": str}) for f in glob.glob("work/highz/cat/1084/meta_*.csv")], ignore_index=True)
meta["mjd"] = pd.to_datetime(meta.t_mean).map(lambda t: t.to_julian_date() - 2400000.5)
def l3key(cell, t0):
    m = meta[(meta.cell == cell) & (meta.filt == "f158")]
    if not len(m): return None, None
    i = int(np.argmin(np.abs(m.mjd.values - t0))) if np.isfinite(t0) else int(np.argmax(m.exptime.values))
    row = m.iloc[i]; return row.key.replace("/L4/", "/L3/").replace("_cat.parquet", "_coadd.asdf"), row.visit

# reuse helpers defined above by exec of module-level defs from 02_pixels (aperture/annulus/moments/medsig/cog)
src02 = open("code/muse_galsizesz/02_pixels.py").read()
helper_src = src02[src02.index("def aperture"):src02.index("rows = []")]
exec(helper_src)

M = pd.concat([pd.read_parquet(f"work/highz/master/1084_{i}.parquet") for i in range(4)], ignore_index=True)
M["m158_ap"] = 31.4 - 2.5*np.log10(np.where(M.f2_f158.to_numpy(float) > 0, M.f2_f158.to_numpy(float), np.nan))
M["sn158"] = M.f2_f158.to_numpy(float)/M.e2_f158.to_numpy(float)
bycell = {c: g for c, g in M.groupby("cell")}
rows = []; panels = []
for _, r in fails.iterrows():
    sid = int(r.sid); t0 = float(S.loc[sid, "t0_f158"]) if sid in S.index else np.nan
    key, visit = l3key(str(r.cell), t0)
    print(sid, r.cell, "retry key", key, "visit", visit, flush=True)
    if key is None:
        rows.append(dict(sid=sid, verdict="NOT CHECKED (no meta L3 key)")); continue
    try:
        img = l3io.read_array(key, "data").astype(float)
    except Exception as e:
        rows.append(dict(sid=sid, verdict=f"NOT CHECKED (read failed {type(e).__name__})", key=key)); continue
    cellM = bycell.get(str(r.cell))
    stars = cellM[(cellM.ext_f158 < 0.10) & (cellM.sn158 >= 20) & (cellM.m158_ap >= 19) & (cellM.m158_ap <= 24)] if cellM is not None else cellM
    def meas(cx, cy):
        sky = annulus_sky(img, cx, cy)
        f02 = aperture(img-sky, cx, cy, 3.64); f04 = aperture(img-sky, cx, cy, 7.27)
        f10 = aperture(img-sky, cx, cy, 18.2); f20 = aperture(img-sky, cx, cy, 36.4)
        mx, my, smaj, smin, pa = moments(img, cx, cy, sky)
        pr50, tot = cog_r50(img, cx, cy, sky)
        return dict(f02=f02, growth=(f04/f02 if f02 > 0 else np.nan), extent=(f10/f04 if f04 > 0 else np.nan),
                    smaj_px=smaj, smin_px=smin, pa_deg=pa, offset_px=float(np.hypot(mx-cx, my-cy)), pix_r50=pr50)
    sg = [meas(float(sr.x), float(sr.y))["growth"] for _, sr in stars.head(40).iterrows()] if stars is not None and len(stars) else []
    gmed, gsig = medsig(sg)
    cx, cy = float(r.x), float(r.y); mm = meas(cx, cy)
    ratio = mm["pix_r50"]/float(r.r50_cat) if np.isfinite(mm["pix_r50"]) and float(r.r50_cat) > 0 else np.nan
    reasons = []
    if not (np.isfinite(mm["offset_px"]) and mm["offset_px"] <= 10): reasons.append("offset")
    if not (np.isfinite(mm["f02"]) and mm["f02"] > 0): reasons.append("no-flux")
    if not (np.isfinite(ratio) and 0.5 <= ratio <= 2.0): reasons.append("r50-ratio")
    if not (np.isfinite(mm["growth"]) and np.isfinite(gmed) and mm["growth"] > gmed): reasons.append("unresolved-or-star-growth")
    verdict = "PASS-VERIFY-RETRY" if not reasons else "FAIL-RETRY:" + ";".join(reasons)
    half = 55
    x0, x1 = int(max(cx-half, 0)), int(min(cx+half+1, img.shape[1])); y0, y1 = int(max(cy-half, 0)), int(min(cy+half+1, img.shape[0]))
    panels.append((r, img[y0:y1, x0:x1].copy(), cx-x0, cy-y0, verdict))
    rows.append(dict(sid=sid, cell=str(r.cell), key=key, visit=visit, first_verdict=r.verdict_quant,
                     pix_r50=mm["pix_r50"], r50_ratio=ratio, growth=mm["growth"], star_growth_med=gmed,
                     offset_px=mm["offset_px"], f02=mm["f02"], verdict_retry=verdict))
    print(" ", verdict, "ratio", round(ratio,2) if np.isfinite(ratio) else None, "off", round(mm["offset_px"],1) if np.isfinite(mm["offset_px"]) else None, flush=True)
    del img
pd.DataFrame(rows).to_csv("work/muse_galsizesz/pixel_retry.csv", index=False)
fig, axes = plt.subplots(1, len(panels), figsize=(3*len(panels), 3.2)); axes = np.atleast_1d(axes)
for ax, (r, cut, ccx, ccy, verdict) in zip(axes, panels):
    med = np.nanmedian(cut); mad = np.nanmedian(np.abs(cut-med))*1.4826 + 1e-30
    ax.imshow(np.arcsinh(np.clip((cut-med)/(3*mad), -2, 10)), origin="lower", cmap="gray_r", vmin=-1, vmax=3)
    ax.plot([ccx], [ccy], "r+", ms=10, mew=2)
    ax.set_title("sid %d %s" % (int(r.sid), verdict), fontsize=7); ax.set_xticks([]); ax.set_yticks([])
fig.tight_layout(); fig.savefig("work/muse_galsizesz/pixel_retry_montage.png", dpi=100); plt.close(fig)
print("DONE 02b")
