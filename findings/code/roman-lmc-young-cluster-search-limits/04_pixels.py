import os
os.environ["OMP_NUM_THREADS"] = "1"; os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"; os.environ["NUMEXPR_NUM_THREADS"] = "1"
import numpy as np, pandas as pd, requests
import asdf
from astropy.coordinates import SkyCoord
import astropy.units as u
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "work/muse_lmcclusters"); PIXD = os.path.join(OUT, "pixels")
os.makedirs(PIXD, exist_ok=True)
import tempfile
TMP = os.path.join(tempfile.gettempdir(), "muse_lmcclusters_coadd.asdf")
B = "https://stpubdata.s3.amazonaws.com/roman/public/1018/L3/"
H = {"User-Agent": "sky-search-agent (public research)"}
cand = pd.read_csv(os.path.join(OUT, "candidates_cells.csv")).reset_index(drop=True)
BX = 1100  # half-box pixels (~60 arcsec at 0.055"/pix)

def save_png(arr, path, title):
    a = arr.astype(float); a[~np.isfinite(a)] = np.nan
    lo, hi = np.nanpercentile(a, [2, 99.5])
    im = np.clip(np.sqrt(np.clip(a-lo, 0, None))/np.sqrt(max(hi-lo, 1e-9))*255, 0, 255)
    img = Image.fromarray(np.nan_to_num(im).astype(np.uint8)).convert("RGB")
    d = ImageDraw.Draw(img); h, w = img.size
    d.line([(w//2-6, h//2), (w//2+6, h//2)], fill=(255, 0, 0), width=2)
    d.line([(w//2, h//2-6), (w//2, h//2+6)], fill=(255, 0, 0), width=2)
    d.text((4, 4), title, fill=(255, 255, 0)); img.save(path)

rows = []
def cell_order(cell):
    g = cand[cand.cell == cell]
    return (0 if (~g.SIMBAD_known120).any() else 1, cell)
for cell in sorted(cand.cell.unique(), key=cell_order):
    grp = cand[cand.cell == cell]
    if all(os.path.exists(os.path.join(PIXD, f"cand{idx:02d}.png")) for idx in grp.index):
        print("cell", cell, "skip (cutouts exist)", flush=True); continue
    key = f"r01018_p_v01003001001001_{cell}_f146_coadd.asdf"
    print("cell", cell, "n=", len(grp), flush=True)
    with requests.get(B + key, headers=H, timeout=900, stream=True) as r:
        r.raise_for_status()
        with open(TMP, "wb") as f:
            for chunk in r.iter_content(1 << 20): f.write(chunk)
    with asdf.open(TMP, lazy_load=True) as af:
        m = af.tree["roman"]; w = m.meta.wcs; data = m.data
        ny, nx = data.shape
        for idx, r in grp.iterrows():
            sc = SkyCoord(float(r.ra)*u.deg, float(r.dec)*u.deg)
            yy, xx = w.world_to_array_index(sc)
            px, py = float(xx), float(yy)
            cx, cy = int(round(px)), int(round(py))
            y0, y1 = max(cy-BX, 0), min(cy+BX, ny); x0, x1 = max(cx-BX, 0), min(cx+BX, nx)
            cut = np.array(data[y0:y1, x0:x1], dtype=float)
            # pad to symmetric box so cross stays centred
            pad_y = ( (2*BX) - cut.shape[0]); pad_x = ((2*BX) - cut.shape[1])
            if pad_y > 0 or pad_x > 0:
                cut = np.pad(cut, ((pad_y//2, pad_y-pad_y//2), (pad_x//2, pad_x-pad_x//2)), constant_values=np.nan)
            h4 = (cut.shape[0]//4)*4; w4 = (cut.shape[1]//4)*4
            binned = np.nanmean(cut[:h4, :w4].reshape(h4//4, 4, w4//4, 4), axis=(1, 3))
            known = r.SIMBAD_nearest if isinstance(r.SIMBAD_nearest, str) else ""
            title = f"#{idx} {r.channel} R{int(r.R_arcsec)} S={r.S:.1f} {known[:18]}"
            save_png(binned, os.path.join(PIXD, f"cand{idx:02d}.png"), title)
            rows.append(dict(idx=int(idx), cell=cell, gwcs_px=px, gwcs_py=py,
                             margin_arcsec=float(min(px, nx-px, py, ny-py)*0.055),
                             png=f"pixels/cand{idx:02d}.png"))
            print(" ", idx, "px", round(px,1), "py", round(py,1), flush=True)
    if os.path.exists(TMP): os.remove(TMP)
new = pd.DataFrame(rows)
_pc = os.path.join(OUT, "pixel_checks.csv")
if os.path.exists(_pc) and len(new):
    _old = pd.read_csv(_pc)
    new = pd.concat([_old, new], ignore_index=True).drop_duplicates(subset="idx", keep="last").sort_values("idx")
new.to_csv(_pc, index=False)
print("DONE", len(rows))
