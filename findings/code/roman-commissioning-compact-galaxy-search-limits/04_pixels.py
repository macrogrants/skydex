import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Pixel verification per RULES §8 for A3 passers. Range-reads one F158 L3 coadd
# per occupied cell (no retained downloads), measures growth vs same-cell stars.
# usage: 04_pixels.py <prog>   (run per program; one worker each, max 2)
import sys, warnings, re
warnings.simplefilter("ignore")
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, "code/highz"); import l3io
prog = sys.argv[1]
A = pd.read_csv("work/muse_compactgal/results/candidates_A3.csv", dtype={"prog": str})
A = A[(A.prog == prog) & (A.A3_pass == True)].reset_index(drop=True)
print(prog, "A3 passers to pixel-check", len(A), "cells", A.cell.nunique(), flush=True)
if prog == "1062": fs = ["work/highz/master/1062_0.parquet", "work/highz/master/1062_1.parquet"]
elif prog == "1084": fs = [f"work/highz/master/1084_{i}.parquet" for i in range(4)]
elif prog == "1049": fs = ["work/muse_compactgal/master/1049_0.parquet"]
else: fs = ["work/muse_compactgal/master/1061_0.parquet"]
M = pd.concat([pd.read_parquet(p) for p in fs], ignore_index=True)
M["m158_ap"] = 31.4 - 2.5 * np.log10(np.where(M.f2_f158.to_numpy(float) > 0, M.f2_f158.to_numpy(float), np.nan))
M["sn158"] = M.f2_f158.to_numpy(float) / M.e2_f158.to_numpy(float)
# L3 keys for needed cells (Amendment A4, 2026-12-12: LARGEST F158 coadd key per cell).
# Fault found on the first 1084 run: taking the first key in keys.tsv order picked a
# 4.8 MB v020 coadd for cell 270p72x67y65 whose image does not cover the catalogue
# x,y (all growth values NaN, 12 passers misclassified star/GC-like). The largest
# coadd per cell is the deepest visit stack and covers the cell grid. No threshold
# in RULES SS8 was changed by this fix; it was made before any 1049/1061 pixel
# inspection, and the affected 1084 cell results are superseded by the rerun.
need = set(A.cell.astype(str))
keymap = {}; keysize = {}
cellpat = re.compile(r"_([0-9]{3}[mp][0-9]+x[0-9]+y[0-9]+)_f158_coadd\.asdf$")
for line in open("data/index/keys.tsv"):
    if "/L3/" not in line or "_f158_coadd" not in line or ("/%s/" % prog) not in line: continue
    parts = line.rstrip("\n").split("\t")
    m = cellpat.search(parts[0])
    if m and m.group(1) in need:
        try: sz = int(parts[2]) if len(parts) > 2 else 0
        except Exception: sz = 0
        if m.group(1) not in keymap or sz > keysize[m.group(1)]:
            keymap[m.group(1)] = parts[0]; keysize[m.group(1)] = sz
print("L3 keys found", len(keymap), "of", len(need), flush=True)
os.makedirs(f"work/muse_compactgal/stamps/{prog}", exist_ok=True)
def aperture(img, cx, cy, r):
    x0, x1 = int(max(cx - r - 1, 0)), int(min(cx + r + 2, img.shape[1])); y0, y1 = int(max(cy - r - 1, 0)), int(min(cy + r + 2, img.shape[0]))
    yy, xx = np.mgrid[y0:y1, x0:x1]
    m = (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r
    return float(np.nansum(img[y0:y1, x0:x1][m]))
def annulus_sky(img, cx, cy, r1=36, r2=72):
    x0, x1 = int(max(cx - r2 - 1, 0)), int(min(cx + r2 + 2, img.shape[1])); y0, y1 = int(max(cy - r2 - 1, 0)), int(min(cy + r2 + 2, img.shape[0]))
    yy, xx = np.mgrid[y0:y1, x0:x1]; rr = np.hypot(xx - cx, yy - cy)
    v = img[y0:y1, x0:x1][(rr >= r1) & (rr < r2)]
    return float(np.nanmedian(v)) if len(v) else 0.0
def moments(img, cx, cy, sky, half=30):
    x0, x1 = int(max(cx - half, 0)), int(min(cx + half + 1, img.shape[1])); y0, y1 = int(max(cy - half, 0)), int(min(cy + half + 1, img.shape[0]))
    yy, xx = np.mgrid[y0:y1, x0:x1]; w = np.clip(img[y0:y1, x0:x1] - sky, 0, None)
    if w.sum() <= 0: return (np.nan, np.nan, np.nan, np.nan)
    mx = float((w * xx).sum() / w.sum()); my = float((w * yy).sum() / w.sum())
    cxx = float((w * (xx - mx) ** 2).sum() / w.sum()); cyy = float((w * (yy - my) ** 2).sum() / w.sum()); cxy = float((w * (xx - mx) * (yy - my)).sum() / w.sum())
    cov = np.array([[cxx, cxy], [cxy, cyy]]); ev, vec = np.linalg.eigh(cov)
    pa = float(np.degrees(np.arctan2(vec[1, 1], vec[0, 1])))  # major axis PA (x east in image coords)
    return (mx, my, float(np.sqrt(max(ev[1], 0))), float(np.sqrt(max(ev[0], 0))), pa)
rows = []
for cell, grp in A.groupby("cell"):
    key = keymap.get(str(cell))
    if key is None:
        for _, r in grp.iterrows(): rows.append(dict(prog=prog, cell=cell, ra=r.ra, dec=r.dec, pixel_class="NOT CHECKED (no L3 F158 key)", key=""))
        continue
    try:
        img = l3io.read_array(key, "data").astype(float)
    except Exception as e:
        for _, r in grp.iterrows(): rows.append(dict(prog=prog, cell=cell, ra=r.ra, dec=r.dec, pixel_class="NOT CHECKED (read failed %s)" % type(e).__name__, key=key))
        continue
    cellM = M[M.cell == cell]
    stars = cellM[(cellM.ext_f158 < 0.10) & (cellM.sn158 >= 20) & (cellM.m158_ap >= 19) & (cellM.m158_ap <= 24)]
    def meas(cx, cy):
        sky = annulus_sky(img, cx, cy)
        f2 = aperture(img - sky, cx, cy, 3.64); f4 = aperture(img - sky, cx, cy, 7.27); f18 = aperture(img - sky, cx, cy, 18.0)
        mo = moments(img, cx, cy, sky)
        mx, my, smaj, smin, pa = mo if not np.isnan(mo[2]) else (cx, cy, np.nan, np.nan, np.nan)
        return dict(sky=sky, f2=f2, f4=f4, f18=f18, growth=(f4 / f2 if f2 > 0 else np.nan), frac18=(f18 / f4 if f4 > 0 else np.nan),
                    mx=mx, my=my, smaj_px=smaj, smin_px=smin, pa_deg=pa)
    # star reference for this cell (up to 40 stars spread in the cell)
    st = stars.head(40)
    sg = []; sf = []
    for _, sr in st.iterrows():
        mm = meas(float(sr.x), float(sr.y)); sg.append(mm["growth"]); sf.append(mm["frac18"])
    sg = np.array(sg, float); sf = np.array(sf, float)
    sg = sg[np.isfinite(sg)]; sf = sf[np.isfinite(sf)]
    gmed = float(np.median(sg)) if len(sg) else np.nan; gsig = float(1.4826 * np.median(np.abs(sg - gmed))) if len(sg) else np.nan
    fmed = float(np.median(sf)) if len(sf) else np.nan; fsig = float(1.4826 * np.median(np.abs(sf - fmed))) if len(sf) else np.nan
    for _, r in grp.iterrows():
        cx, cy = float(r.x), float(r.y); mm = meas(cx, cy)
        # neighbours within 1 arcsec (18.2 px) in the same cell master
        dpx = np.hypot(cellM.x.to_numpy(float) - cx, cellM.y.to_numpy(float) - cy) * 0.055
        nb = cellM[(dpx < 1.0) & ~(np.isclose(cellM.ra.to_numpy(float), float(r.ra)) & np.isclose(cellM.dec.to_numpy(float), float(r.dec)))]
        nbmin = float(dpx[(dpx < 1.0)].min()) if False else (float(np.min(dpx[(dpx < 1.0) & (dpx > 0.05)])) if np.any((dpx < 1.0) & (dpx > 0.05)) else np.nan)
        bright = cellM[(cellM.m158_ap < 19) & (np.hypot(cellM.x.to_numpy(float) - cx, cellM.y.to_numpy(float) - cy) * 0.055 < 30)]
        spike = False; bright_dist = float(np.min(np.hypot(bright.x.to_numpy(float) - cx, bright.y.to_numpy(float) - cy) * 0.055)) if len(bright) else np.nan
        if len(bright) and np.isfinite(mm["pa_deg"]):
            b = bright.iloc[np.argmin(np.hypot(bright.x.to_numpy(float) - cx, bright.y.to_numpy(float) - cy) * 0.055)]
            ang = float(np.degrees(np.arctan2(float(b.y) - cy, float(b.x) - cx)))
            dpa = abs((mm["pa_deg"] - ang + 90) % 180 - 90)
            spike = dpa < 20
        growth_pass = np.isfinite(mm["growth"]) and np.isfinite(gmed) and mm["growth"] > gmed + 3 * gsig
        blend = np.isfinite(nbmin) and nbmin < 1.0
        normal = np.isfinite(mm["frac18"]) and np.isfinite(fmed) and mm["frac18"] > max(fmed + 5 * fsig, 1.6)
        if blend or spike: cls = "artefact"
        elif not growth_pass: cls = "star/GC-like"
        elif normal: cls = "normal galaxy"
        else: cls = "compact-galaxy candidate"
        # stamp: source + nearest star comparison
        half = 55
        x0, x1 = int(max(cx - half, 0)), int(min(cx + half + 1, img.shape[1])); y0, y1 = int(max(cy - half, 0)), int(min(cy + half + 1, img.shape[0]))
        cut = img[y0:y1, x0:x1]
        fig, ax = plt.subplots(figsize=(5, 5))
        med = np.nanmedian(cut); mad = np.nanmedian(np.abs(cut - med)) * 1.4826 + 1e-30
        ax.imshow(np.arcsinh(np.clip((cut - med) / (3 * mad), -2, 10)), origin="lower", cmap="gray_r", vmin=-1, vmax=3)
        ax.plot(cx - x0, cy - y0, "r+", ms=14, mew=2)
        for rr, cc in [(3.64, "c"), (7.27, "cyan"), (18.0, "y")]:
            ax.add_patch(plt.Circle((cx - x0, cy - y0), rr, fill=False, color=cc, lw=1))
        ax.set_title("%s %s cell %s\nRA %.5f Dec %.5f growth %.2f (stars %.2f+-%.2f) class=%s" % (prog, str(cell), cell, r.ra, r.dec, mm["growth"] if np.isfinite(mm["growth"]) else -1, gmed, gsig, cls), fontsize=8)
        fig.tight_layout(); fig.savefig(f"work/muse_compactgal/stamps/{prog}/stamp_{prog}_{cell}_{float(r.ra):.4f}_{float(r.dec):.4f}.png", dpi=90); plt.close(fig)
        rows.append(dict(prog=prog, cell=cell, ra=float(r.ra), dec=float(r.dec), x=cx, y=cy, key=key, growth=mm["growth"], star_growth_med=gmed, star_growth_sig=gsig,
                         frac18=mm["frac18"], star_frac18_med=fmed, star_frac18_sig=fsig, smaj_px=mm["smaj_px"], smin_px=mm["smin_px"], pa_deg=mm["pa_deg"],
                         neighbour_min_arcsec=nbmin, bright_star_dist_arcsec=bright_dist, spike_align=spike, pixel_class=cls,
                         m158_ap=float(r.m158_ap), r50_f158=float(r.r50_f158), q_f158=float(r.q_f158), cluster_z=float(r.cluster_z), re_dec_kpc=float(r.re_dec_kpc), M158_cond=float(r.M158_cond)))
        print(prog, cell, r.ra, r.dec, cls, "growth", mm["growth"], flush=True)
    del img
R = pd.DataFrame(rows); outp = f"work/muse_compactgal/results/pixel_{prog}.csv"; R.to_csv(outp, index=False)
print("wrote", outp, R.pixel_class.value_counts().to_dict() if len(R) else {})
