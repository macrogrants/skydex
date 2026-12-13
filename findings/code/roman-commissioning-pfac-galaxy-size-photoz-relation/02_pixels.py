import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# muse_galsizesz step 02: pixel spot-check per frozen RULES section 8 (method copied read-only
# from code/muse_sizeoutliers/02_pixels.py incl. Amendment A2 +-30px moments box; l3io copied unchanged).
# Range reads only; raw arrays deleted after each cell; only a montage PNG is retained.
import sys, warnings, re
warnings.simplefilter("ignore")
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, "code/muse_galsizesz"); import l3io

A = pd.read_csv("work/muse_galsizesz/pixel_subset.csv")
print("pixel targets", len(A), "cells", A.cell.nunique(), flush=True)
M = pd.concat([pd.read_parquet(f"work/highz/master/1084_{i}.parquet") for i in range(4)], ignore_index=True)
M["m158_ap"] = 31.4 - 2.5*np.log10(np.where(M.f2_f158.to_numpy(float) > 0, M.f2_f158.to_numpy(float), np.nan))
M["sn158"] = M.f2_f158.to_numpy(float)/M.e2_f158.to_numpy(float)
need = set(A.cell.astype(str)); keymap = {}
cellpat = re.compile(r"_([0-9]{3}[mp][0-9]+x[0-9]+y[0-9]+)_f158_coadd\.asdf$")
for line in open("data/index/keys.tsv"):
    if "/L3/" not in line or "_f158_coadd" not in line or "/1084/" not in line: continue
    m = cellpat.search(line.split("\t")[0])
    if m and m.group(1) in need and m.group(1) not in keymap:
        keymap[m.group(1)] = line.split("\t")[0]
    if len(keymap) == len(need): break
print("L3 keys found", len(keymap), "of", len(need), flush=True)
del M

M = pd.concat([pd.read_parquet(f"work/highz/master/1084_{i}.parquet") for i in range(4)], ignore_index=True)
M["m158_ap"] = 31.4 - 2.5*np.log10(np.where(M.f2_f158.to_numpy(float) > 0, M.f2_f158.to_numpy(float), np.nan))
M["sn158"] = M.f2_f158.to_numpy(float)/M.e2_f158.to_numpy(float)
bycell = {c: g for c, g in M.groupby("cell")}

def aperture(img, cx, cy, r):
    x0, x1 = int(max(cx-r-1, 0)), int(min(cx+r+2, img.shape[1])); y0, y1 = int(max(cy-r-1, 0)), int(min(cy+r+2, img.shape[0]))
    yy, xx = np.mgrid[y0:y1, x0:x1]; m = (xx-cx)**2+(yy-cy)**2 <= r*r
    return float(np.nansum(img[y0:y1, x0:x1][m]))
def annulus_sky(img, cx, cy, r1=73, r2=109):
    x0, x1 = int(max(cx-r2-1, 0)), int(min(cx+r2+2, img.shape[1])); y0, y1 = int(max(cy-r2-1, 0)), int(min(cy+r2+2, img.shape[0]))
    yy, xx = np.mgrid[y0:y1, x0:x1]; rr = np.hypot(xx-cx, yy-cy)
    v = img[y0:y1, x0:x1][(rr >= r1) & (rr < r2)]
    return float(np.nanmedian(v)) if len(v) else 0.0
def moments(img, cx, cy, sky, half=30):
    x0, x1 = int(max(cx-half, 0)), int(min(cx+half+1, img.shape[1])); y0, y1 = int(max(cy-half, 0)), int(min(cy+half+1, img.shape[0]))
    yy, xx = np.mgrid[y0:y1, x0:x1]; sub = img[y0:y1, x0:x1]
    w = np.clip(np.where(np.isfinite(sub), sub-sky, 0.0), 0, None)
    if w.sum() <= 0: return (cx, cy, np.nan, np.nan, np.nan)
    mx = float((w*xx).sum()/w.sum()); my = float((w*yy).sum()/w.sum())
    cxx = float((w*(xx-mx)**2).sum()/w.sum()); cyy = float((w*(yy-my)**2).sum()/w.sum()); cxy = float((w*(xx-mx)*(yy-my)).sum()/w.sum())
    cov = np.array([[cxx, cxy], [cxy, cyy]]); ev, vec = np.linalg.eigh(cov)
    pa = float(np.degrees(np.arctan2(vec[1,1], vec[0,1])))
    return (mx, my, float(np.sqrt(max(ev[1],0))), float(np.sqrt(max(ev[0],0))), pa)
def medsig(v):
    v = np.array([x for x in v if np.isfinite(x)], float)
    if len(v) == 0: return np.nan, np.nan
    med = float(np.median(v)); return med, float(1.4826*np.median(np.abs(v-med)))
def cog_r50(img, cx, cy, sky, rmax_px=36):
    x0, x1 = int(max(cx-rmax_px-2, 0)), int(min(cx+rmax_px+3, img.shape[1])); y0, y1 = int(max(cy-rmax_px-2, 0)), int(min(cy+rmax_px+3, img.shape[0]))
    yy, xx = np.mgrid[y0:y1, x0:x1]; sub = img[y0:y1, x0:x1]-sky
    rr = np.hypot(xx-cx, yy-cy).ravel(); vals = sub.ravel()
    ok = np.isfinite(vals); rr, vals = rr[ok], vals[ok]
    order = np.argsort(rr); rr, vals = rr[order], vals[order]
    cum = np.cumsum(vals); total = float(cum[rr <= rmax_px][-1]) if np.any(rr <= rmax_px) else np.nan
    if not np.isfinite(total) or total <= 0: return np.nan, total
    half = 0.5*total
    j = int(np.searchsorted(cum, half))
    if j >= len(rr): return np.nan, total
    return float(rr[j]*0.055), total

rows = []; panels = []
for cell, grp in A.groupby("cell"):
    key = keymap.get(str(cell))
    if key is None:
        for _, r in grp.iterrows():
            rows.append(dict(sid=int(r.sid), cell=cell, verdict="NOT CHECKED (no L3 F158 key)", key=""))
        continue
    try:
        img = l3io.read_array(key, "data").astype(float)
    except Exception as e:
        for _, r in grp.iterrows():
            rows.append(dict(sid=int(r.sid), cell=cell, verdict=f"NOT CHECKED (read failed {type(e).__name__})", key=key))
        continue
    cellM = bycell.get(str(cell))
    if cellM is None:
        for _, r in grp.iterrows(): rows.append(dict(sid=int(r.sid), cell=cell, verdict="NOT CHECKED (cell not in master)", key=key))
        del img; continue
    stars = cellM[(cellM.ext_f158 < 0.10) & (cellM.sn158 >= 20) & (cellM.m158_ap >= 19) & (cellM.m158_ap <= 24)]
    def meas(cx, cy):
        sky = annulus_sky(img, cx, cy)
        f02 = aperture(img-sky, cx, cy, 3.64); f04 = aperture(img-sky, cx, cy, 7.27)
        f10 = aperture(img-sky, cx, cy, 18.2); f20 = aperture(img-sky, cx, cy, 36.4)
        mx, my, smaj, smin, pa = moments(img, cx, cy, sky)
        pr50, tot = cog_r50(img, cx, cy, sky)
        return dict(sky=sky, f02=f02, f04=f04, f10=f10, f20=f20,
                    growth=(f04/f02 if f02 > 0 else np.nan), extent=(f10/f04 if f04 > 0 else np.nan),
                    mx=mx, my=my, smaj_px=smaj, smin_px=smin, pa_deg=pa,
                    offset_px=float(np.hypot(mx-cx, my-cy)), pix_r50=pr50, cog_total=tot)
    sg = []
    for _, sr in stars.head(40).iterrows(): sg.append(meas(float(sr.x), float(sr.y))["growth"])
    gmed, gsig = medsig(sg)
    for _, r in grp.iterrows():
        cx, cy = float(r.x), float(r.y); mm = meas(cx, cy)
        dpx = np.hypot(cellM.x.to_numpy(float)-cx, cellM.y.to_numpy(float)-cy)*0.055
        oth = dpx > 0.05
        nbmin = float(np.min(dpx[oth])) if np.any(oth) else np.nan
        ratio = mm["pix_r50"]/float(r.r50_f158) if np.isfinite(mm["pix_r50"]) and float(r.r50_f158) > 0 else np.nan
        reasons = []
        if not (np.isfinite(mm["offset_px"]) and mm["offset_px"] <= 10): reasons.append("offset")
        if not (np.isfinite(mm["f02"]) and mm["f02"] > 0): reasons.append("no-flux")
        if not (np.isfinite(ratio) and 0.5 <= ratio <= 2.0): reasons.append("r50-ratio")
        if not (np.isfinite(mm["growth"]) and np.isfinite(gmed) and mm["growth"] > gmed): reasons.append("unresolved-or-star-growth")
        verdict = "PASS-VERIFY" if not reasons else "FAIL:" + ";".join(reasons)
        half = 55
        x0, x1 = int(max(cx-half, 0)), int(min(cx+half+1, img.shape[1])); y0, y1 = int(max(cy-half, 0)), int(min(cy+half+1, img.shape[0]))
        cut = img[y0:y1, x0:x1].copy()
        panels.append((r, cut, cx-x0, cy-y0, verdict))
        rows.append(dict(sid=int(r.sid), role=r.role, z_bin=int(r.z_bin), mag_bin=int(r.mag_bin), cell=str(cell),
                         ra=float(r.ra), dec=float(r.dec), x=cx, y=cy, key=key, z_phot=float(r.z_phot), m_f158=float(r.m_f158),
                         r50_cat=float(r.r50_f158), pix_r50=mm["pix_r50"], r50_ratio=ratio, growth=mm["growth"],
                         star_growth_med=gmed, star_growth_sig=gsig, extent=mm["extent"], smaj_px=mm["smaj_px"],
                         smin_px=mm["smin_px"], pa_deg=mm["pa_deg"], offset_px=mm["offset_px"], f02=mm["f02"],
                         neighbour_min_arcsec=nbmin, single_visit=bool(r.single_visit), ncov_f158=float(r.ncov_f158),
                         verdict_quant=verdict, visual_class=""))
        print(cell, int(r.sid), r.role, verdict, "ratio", round(ratio,2) if np.isfinite(ratio) else None,
              "off", round(mm["offset_px"],1) if np.isfinite(mm["offset_px"]) else None, flush=True)
    del img
R = pd.DataFrame(rows); R.to_csv("work/muse_galsizesz/pixel_results.csv", index=False)
print(R.verdict_quant.value_counts(dropna=False).to_dict() if len(R) else "empty", flush=True)
# montage (only retained stamp product)
n = len(panels); ncol = 6; nrow = int(np.ceil(n/ncol)) if n else 1
fig, axes = plt.subplots(nrow, ncol, figsize=(15, 2.7*nrow)); axes = np.atleast_1d(axes).ravel()
for ax, (r, cut, ccx, ccy, verdict) in zip(axes, panels):
    med = np.nanmedian(cut); mad = np.nanmedian(np.abs(cut-med))*1.4826 + 1e-30
    ax.imshow(np.arcsinh(np.clip((cut-med)/(3*mad), -2, 10)), origin="lower", cmap="gray_r", vmin=-1, vmax=3)
    ax.plot([ccx], [ccy], "r+", ms=10, mew=2)
    ax.set_title("sid %d z%.2f m%.1f\ncat r50 %.2f %s" % (int(r.sid), float(r.z_phot), float(r.m_f158), float(r.r50_f158), verdict), fontsize=7)
    ax.set_xticks([]); ax.set_yticks([])
for ax in axes[n:]: ax.axis("off")
fig.tight_layout(); fig.savefig("work/muse_galsizesz/pixel_montage.png", dpi=100); plt.close(fig)
print("montage panels", n, flush=True)
print("DONE 02")
