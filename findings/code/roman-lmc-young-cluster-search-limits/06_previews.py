import os
os.environ["OMP_NUM_THREADS"] = "1"; os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"; os.environ["NUMEXPR_NUM_THREADS"] = "1"
import numpy as np, pandas as pd, requests, io
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "work/muse_lmcclusters"); PD = os.path.join(OUT, "pixels_preview")
os.makedirs(PD, exist_ok=True)
B = "https://stpubdata.s3.amazonaws.com/roman/public/1018/L3/"
H = {"User-Agent": "sky-search-agent (public research)"}
cand = pd.read_csv(os.path.join(OUT, "candidates_cells.csv")).reset_index(drop=True)
for cell, grp in cand.groupby("cell"):
    key = f"r01018_p_v01003001001001_{cell}_f146_preview.png"
    r = requests.get(B + key, headers=H, timeout=120); r.raise_for_status()
    im = Image.open(io.BytesIO(r.content)).convert("RGB")
    W, Hh = im.size
    for idx, row in grp.iterrows():
        px = row.px / 5000.0 * W; py = row.py / 5000.0 * Hh
        half = int(75 / 275.0 * W)  # 75 arcsec half-width
        x0, x1 = int(max(px-half, 0)), int(min(px+half, W))
        y0, y1 = int(max(py-half, 0)), int(min(py+half, Hh))
        cut = im.crop((x0, y0, x1, y1)).copy()
        d = ImageDraw.Draw(cut)
        cx, cy = px - x0, py - y0
        d.line([(cx-7, cy), (cx+7, cy)], fill=(255, 0, 0), width=2)
        d.line([(cx, cy-7), (cx, cy+7)], fill=(255, 0, 0), width=2)
        known = row.SIMBAD_nearest if isinstance(row.SIMBAD_nearest, str) else ""
        d.text((4, 4), f"#{idx} {row.channel} R{int(row.R_arcsec)} S={row.S:.1f} {known[:16]}", fill=(255, 255, 0))
        cut.save(os.path.join(PD, f"cand{idx:02d}.png"))
    print(cell, len(grp), "done", flush=True)
print("DONE")
