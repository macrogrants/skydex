import os
os.environ["OMP_NUM_THREADS"] = "1"; os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"; os.environ["NUMEXPR_NUM_THREADS"] = "1"
# Audit 2026-12-12: science-pixel radial profiles from L3 F146 coadd cells for the
# 15 SIMBAD-unmatched groups plus 5 known-cluster controls (idx 0,1,2,3,7).
# One cell at a time, deleted after use. Pixel scale 0.055 arcsec/px (as 04_pixels.py).
import numpy as np, pandas as pd, requests, tempfile
import asdf
from astropy.coordinates import SkyCoord
import astropy.units as u
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "work/muse_lmcclusters")
TMP = os.path.join(tempfile.gettempdir(), "muse_lmcclusters_profile.asdf")
B = "https://stpubdata.s3.amazonaws.com/roman/public/1018/L3/"
H = {"User-Agent": "sky-search-agent (public research)"}
cand = pd.read_csv(os.path.join(OUT, "candidates_cells.csv")).reset_index(drop=True)
targets = [i for i in range(60) if str(cand.SIMBAD_known120[i]) != "True"] + [0,1,2,3,7]
BINS = [(0,2),(2,7.5),(7.5,15),(15,30),(30,60),(60,90),(90,180)]
rows = []
for cell, grp in cand.iloc[targets].groupby("cell"):
    key = f"r01018_p_v01003001001001_{cell}_f146_coadd.asdf"
    print("cell", cell, "targets", list(grp.index), flush=True)
    try:
        with requests.get(B + key, headers=H, timeout=900, stream=True) as r:
            r.raise_for_status()
            with open(TMP, "wb") as f:
                for chunk in r.iter_content(1 << 20): f.write(chunk)
        with asdf.open(TMP, lazy_load=True) as af:
            m = af.tree["roman"]; w = m.meta.wcs; data = m.data
            ny, nx = data.shape
            HD = 3600  # +-198 arcsec window half size in px
            for idx, r in grp.iterrows():
                sc = SkyCoord(float(r.ra)*u.deg, float(r.dec)*u.deg)
                yy, xx = w.world_to_array_index(sc)
                px, py = float(xx), float(yy)
                cx, cy = int(round(px)), int(round(py))
                y0, y1 = max(cy-HD,0), min(cy+HD,ny); x0, x1 = max(cx-HD,0), min(cx+HD,nx)
                cut = np.array(data[y0:y1, x0:x1], dtype=float)
                yy2, xx2 = np.mgrid[y0:y1, x0:x1]
                dist = np.hypot(xx2-px, py-yy2) * 0.055
                row = dict(idx=int(idx), cell=cell, channel=r.channel, R_arcsec=float(r.R_arcsec),
                           known120=str(r.SIMBAD_known120), simbad=str(r.SIMBAD_nearest),
                           gwcs_px=px, gwcs_py=py, margin_arcsec=float(min(px,nx-px,py,ny-py)*0.055))
                finite = np.isfinite(cut)
                for lo,hi in BINS:
                    msk = (dist>=lo)&(dist<hi)&finite
                    row[f"mean_{lo:g}_{hi:g}"] = float(np.mean(cut[msk])) if msk.any() else np.nan
                    exp = np.pi*(hi*hi-lo*lo)/(0.055**2)
                    row[f"cov_{lo:g}_{hi:g}"] = float(msk.sum()/exp) if exp>0 else np.nan
                cen = cut[(dist<30)&finite]
                row["max_30arcsec"] = float(np.max(cen)) if len(cen) else np.nan
                row["mean90_180_over_mean0_15"] = row["mean_90_180"]/row["mean_0_15"] if row.get("mean_0_15") else np.nan
                rows.append(row); print(" ", idx, "done", flush=True)
    finally:
        if os.path.exists(TMP): os.remove(TMP)
pd.DataFrame(rows).sort_values("idx").to_csv(os.path.join(OUT, "pixel_profiles.csv"), index=False)
print("DONE", len(rows))
