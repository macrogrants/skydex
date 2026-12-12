import os
os.environ["OMP_NUM_THREADS"] = "1"; os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"; os.environ["NUMEXPR_NUM_THREADS"] = "1"
import numpy as np, pandas as pd, requests, tempfile
import asdf
from astropy.coordinates import SkyCoord
import astropy.units as u
from PIL import Image, ImageDraw
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "work/muse_oldclusters"); PIXD = os.path.join(OUT, "pixels"); os.makedirs(PIXD, exist_ok=True)
TMP = os.path.join(tempfile.gettempdir(), "muse_oldclusters_coadd.asdf")
B = "https://stpubdata.s3.amazonaws.com/roman/public/1018/L3/"
H = {"User-Agent": "sky-search-agent (public research)"}
cand = pd.read_csv(os.path.join(OUT, "candidates_cells_coadd.csv")).reset_index(drop=True)
BX = 1100
def save_png(arr, path, title):
    a = arr.astype(float); lo, hi = np.nanpercentile(a, [2,99.5])
    im = np.clip(np.sqrt(np.clip(a-lo,0,None))/np.sqrt(max(hi-lo,1e-9))*255,0,255)
    img = Image.fromarray(np.nan_to_num(im).astype(np.uint8)).convert("RGB")
    d = ImageDraw.Draw(img); h,w = img.size
    d.line([(w//2-6,h//2),(w//2+6,h//2)], fill=(255,0,0), width=2); d.line([(w//2,h//2-6),(w//2,h//2+6)], fill=(255,0,0), width=2)
    d.text((4,4), title, fill=(255,255,0)); img.save(path)
rows = []
for cell in sorted(cand.cell.unique()):
    grp = cand[cand.cell == cell]
    key = f"r01018_p_v01003001001001_{cell}_f146_coadd.asdf"
    print("cell", cell, "n=", len(grp), flush=True)
    with requests.get(B+key, headers=H, timeout=900, stream=True) as r:
        r.raise_for_status()
        with open(TMP,"wb") as f:
            for chunk in r.iter_content(1<<20): f.write(chunk)
    with asdf.open(TMP, lazy_load=True) as af:
        m = af.tree["roman"]; w = m.meta.wcs; data = m.data; ny,nx = data.shape
        for idx, r in grp.iterrows():
            sc = SkyCoord(float(r.ra)*u.deg, float(r.dec)*u.deg); yy,xx = w.world_to_array_index(sc)
            px,py = float(xx), float(yy); cx,cy = int(round(px)), int(round(py))
            y0,y1 = max(cy-BX,0), min(cy+BX,ny); x0,x1 = max(cx-BX,0), min(cx+BX,nx)
            cut = np.array(data[y0:y1,x0:x1], dtype=float)
            pad_y = (2*BX)-cut.shape[0]; pad_x = (2*BX)-cut.shape[1]
            if pad_y>0 or pad_x>0: cut = np.pad(cut, ((pad_y//2,pad_y-pad_y//2),(pad_x//2,pad_x-pad_x//2)), constant_values=np.nan)
            h4=(cut.shape[0]//4)*4; w4=(cut.shape[1]//4)*4
            binned = np.nanmean(cut[:h4,:w4].reshape(h4//4,4,w4//4,4), axis=(1,3))
            known = r.SIMBAD_nearest if isinstance(r.SIMBAD_nearest,str) else ""
            title = f"#{idx} {r.channel} R{int(r.R_arcsec)} S={r.S:.1f} {known[:18]}"
            save_png(binned, os.path.join(PIXD, f"cand{idx:02d}.png"), title)
            # quantitative pixel concentration on binned cutout (0.22 arcsec/px, centre at image centre)
            yy2, xx2 = np.mgrid[0:binned.shape[0], 0:binned.shape[1]]
            rr = np.hypot(xx2-binned.shape[1]/2.0, yy2-binned.shape[0]/2.0)*0.22
            cm = float(np.nanmean(binned[rr<=15])) if np.any(rr<=15) else np.nan
            am = float(np.nanmean(binned[(rr>=30)&(rr<=60)])) if np.any((rr>=30)&(rr<=60)) else np.nan
            rows.append(dict(idx=int(idx), cell=cell, gwcs_px=px, gwcs_py=py, margin_arcsec=float(min(px,nx-px,py,ny-py)*0.055), png=f"pixels/cand{idx:02d}.png", centre_mean_r15=cm, annulus_mean_30_60=am, centre_annulus_ratio=float(cm/am) if am and np.isfinite(am) else np.nan))
            print(" ", idx, round(px,1), round(py,1), flush=True)
    if os.path.exists(TMP): os.remove(TMP)
pd.DataFrame(rows).to_csv(os.path.join(OUT, "pixel_checks.csv"), index=False)
print("DONE", len(rows))
