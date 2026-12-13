import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
"""Frozen injection grid (RULES.md): circular exponentials n=1,
Re={2,4,8,16} arcsec x mu_e={24..28} mag/arcsec2 at Re, one per config
per subset tile (every 13th included tile), injected into the residual
SB map; recovery = S/N>=5 peak (any kernel) within max(10,Re) arcsec
where baseline had none."""
import sys
sys.path.insert(0, "code/muse_lmcsmooth")
import numpy as np, pandas as pd
from scipy import ndimage
from lmclib import build_tile, detect, BIN_AS, SIGMAS, loadgate

OUT = "work/muse_lmcsmooth"
if loadgate() >= 35:
    print("LOAD GATE >=35 abort"); sys.exit(2)
inv = pd.read_csv(f"{OUT}/tiles_inventory.csv")
inc = inv[inv.included].sort_values("cell").reset_index(drop=True)
subset = inc.iloc[::13].reset_index(drop=True)
print("subset tiles", len(subset), list(subset.cell), flush=True)

RES = [2.0, 4.0, 8.0, 16.0]
MUS = [24, 25, 26, 27, 28]
rows = []
for ti, row in subset.iterrows():
    T = build_tile(row.tile_file)
    resid = T["resid"].astype(float); w = T["w"]
    kernels0, _ = detect(T["resid"], T["w"])
    yy, xx = np.mgrid[0:250, 0:250]
    for ci, (Re, mu) in enumerate([(r, m) for r in RES for m in MUS]):
        rng = np.random.default_rng(20261213 + ti * 1000 + ci)
        # choose usable interior centre
        cx = cy = None
        for _try in range(200):
            tx, ty = int(rng.integers(30, 220)), int(rng.integers(30, 220))
            if w[ty, tx] < 0.5:
                continue
            y0, y1, x0, x1 = ty - 6, ty + 7, tx - 6, tx + 7
            if w[y0:y1, x0:x1].mean() < 0.8:
                continue
            cx, cy = tx, ty; break
        if cx is None:
            rows.append(dict(cell=row.cell, Re=Re, mu_e=mu, status="no_position", recovered=False))
            continue
        Ie = 10 ** ((31.4 - mu) / 2.5)  # nJy/arcsec2 at Re
        r_as = np.hypot(xx - cx, yy - cy) * BIN_AS
        model = Ie * np.exp(-1.678 * (r_as / Re - 1.0))
        model[r_as > 6 * Re + 30] = 0.0
        rad = max(10.0, Re)
        mnear = r_as <= rad
        base_max = max(float(np.max(kernels0[s]["sn"][mnear])) for s in SIGMAS)
        inj_max = 0.0
        resid_inj = resid + model
        for s in SIGMAS:
            sp = s / BIN_AS
            den = kernels0[s]["den"]
            num = ndimage.gaussian_filter(resid_inj * w, sp, mode="constant")
            sm = np.where(den > 0.05, num / np.maximum(den, 1e-12), 0.0)
            sn = sm / kernels0[s]["sigma_sn"]
            inj_max = max(inj_max, float(np.max(sn[mnear])))
        rec = bool(inj_max >= 5.0 and base_max < 5.0)
        rec6 = bool(inj_max >= 6.0 and base_max < 5.0)
        ra_c, dec_c = T["wcs"].pixel_to_world_values(cx * 20 + 10, cy * 20 + 10)
        rows.append(dict(cell=row.cell, visit=row.visit, Re=Re, mu_e=mu, Ie_nJy_as2=float(Ie),
                         x_bin=cx, y_bin=cy, ra=float(np.atleast_1d(ra_c)[0]), dec=float(np.atleast_1d(dec_c)[0]),
                         base_max_sn=base_max, inj_max_sn=inj_max, recovered=rec, recovered_ge6=rec6,
                         status="ok"))
    print(f"tile {row.cell} done rows={len(rows)} load={loadgate():.1f}", flush=True)

df = pd.DataFrame(rows)
df.to_csv(f"{OUT}/injections.csv", index=False)
ok = df[df.status == "ok"]
print(ok.groupby(["Re", "mu_e"])["recovered"].agg(["sum", "count", "mean"]).to_string())
print(ok.groupby(["Re", "mu_e"])["recovered_ge6"].agg(["sum", "count"]).to_string())
print("overall recovered_ge5", int(ok.recovered.sum()), "/", len(ok), " ge6", int(ok.recovered_ge6.sum()))
