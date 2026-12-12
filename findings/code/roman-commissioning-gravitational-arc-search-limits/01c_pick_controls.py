import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
import numpy as np, pandas as pd
sys.path.insert(0, "code/muse_arcs")
import l3io

prog = "1049"
cells = pd.read_csv(f"work/muse_jellyfish/results/cells_{prog}.csv", dtype=str)
cells["ra_c"] = cells.ra_c.astype(float); cells["dec_c"] = cells.dec_c.astype(float)
allC = pd.read_csv("work/muse_jellyfish/results/clusters_frozen.csv", dtype={"prog": str})

def sep(ra, dec, r):
    return float(np.hypot((ra - float(r.ra)) * np.cos(np.radians(dec)), dec - float(r.dec)) * 3600)

rng = np.random.default_rng(20261213)
order = rng.permutation(len(cells))
picked = []
for idx in order:
    if len(picked) >= 2: break
    cr = cells.iloc[idx]
    ra, dec = float(cr.ra_c), float(cr.dec_c)
    ds = [sep(ra, dec, r) for _, r in allC.iterrows()]
    j = int(np.argmin(ds))
    if ds[j] <= float(allC.iloc[j].R) + 300: continue
    if any(np.hypot((ra - p["ra"]) * np.cos(np.radians(dec)), dec - p["dec"]) * 3600 < 500 for p in picked): continue
    img = l3io.read_array(str(cr.key), "data")
    frac = float(np.isfinite(img[2000:3000, 2000:3000]).mean())
    print(str(cr.cell), "central finite frac", round(frac, 3), "dmin", round(ds[j], 1), flush=True)
    del img
    if frac > 0.90:
        picked.append(dict(control_id=f"CTRL{prog}_{len(picked)+1}", prog=prog, ra=ra, dec=dec,
                           cell_hint=str(cr.cell), dmin_arcsec=ds[j], central_finite_frac=frac))
print("picked", picked)
pd.DataFrame(picked).to_csv("work/muse_arcs/results/controls_1049_fix2.csv", index=False)
