"""Cutouts for the Skydex draft: 512 x 512 WebP images (nearest-neighbour enlargement of the north-up 0.055 arcsec/pixel stacks written by
07_cand.py --png), one per filter and state (low, high, high minus low).  The low and high images of a filter share one linear grey scale;
the difference image has its own (zero = mid grey is NOT used: black = positive, the scale runs from -0.15 to 1.0 of the difference peak).
usage: 16_assets.py <outdir> <field>:<oid>:<ea>:<eb> [...]      -> <outdir>/<field>_<oid>_<filter>_<low|high|diff>.webp and assets.csv"""
import os, sys
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_k] = "1"
import numpy as np, pandas as pd, tdelib as L
from PIL import Image
out = sys.argv[1]; os.makedirs(out, exist_ok=True); rows = []
def save(im, lo, hi, path):
    g = np.clip((im - lo) / (hi - lo), 0, 1); g = 1 - np.nan_to_num(g, nan=0.0)          # black = bright
    Image.fromarray((255 * g[::-1]).astype(np.uint8)).resize((512, 512), Image.NEAREST).convert("RGB").save(path, "WEBP", quality=82, method=6)   # row 0 at the bottom = north up
for spec in sys.argv[2:]:
    f, oid, ea, eb = spec.split(":"); z = np.load("%s/png_cand/%s_%s_%s.npz" % (L.field_dir(f), oid, ea, eb)); E = pd.read_csv(L.field_dir(f) + "/epochs.csv")
    for fl in L.FIELDS[f]["filts"]:
        if fl + "_low" not in z.files: continue          # this pair of dates has no image in this filter (pfac1084)
        lo_, hi_, d = z[fl + "_low"], z[fl + "_high"], z[fl + "_diff"]; vmax = np.nanpercentile(np.r_[lo_.ravel(), hi_.ravel()], 99.9); vmin = -0.03 * vmax; dm = np.nanmax(np.abs(d[14:27, 14:27]))
        for tag, im, a, b in (("low", lo_, vmin, vmax), ("high", hi_, vmin, vmax), ("diff", d, -0.15 * dm, dm)):
            p = "%s/%s_%s_%s_%s.webp" % (out, f, oid, fl, tag); save(im, a, b, p); rows.append(dict(file=os.path.basename(p), field=f, oid=oid, pair="%s-%s" % (ea, eb), filt=fl, state=tag, grey_min_nJy_per_pix=a, grey_max_nJy_per_pix=b, bytes=os.path.getsize(p), fov_arcsec=41 * 0.055))
pd.DataFrame(rows).to_csv(out + "/assets.csv", index=False); print(pd.DataFrame(rows).to_string(index=False))
