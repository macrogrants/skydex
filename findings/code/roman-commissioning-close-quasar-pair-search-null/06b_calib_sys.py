"""Set the PSF-model systematic term s per filter from Gaia control stars (rule of section 3 / amendment A3):
s = value that brings the median one-PSF chi2 per pixel (13 x 13 box) of stars with S/N > 100 to 1.
usage: 06b_calib_sys.py <out.json> <cutdir> [<cutdir> ...]   (up to 300 star cutouts per filter, seeded draw)"""
import os, sys, glob, json, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qlib import *
from psfphot import *
import pandas as pd
warnings.simplefilter("ignore"); os.chdir(ROOT)
out = sys.argv[1]; GRID = [0.02, 0.035, 0.05, 0.065, 0.08, 0.10, 0.13]
metas = []
for cd in sys.argv[2:]:
    for f in sorted(glob.glob(cd + "/cut_*.parquet")):
        m = pd.read_parquet(f, columns=["kind", "filt", "psf", "xdet", "ydet", "G"]); m["shard"] = f[:-8]; m["i"] = np.arange(len(m)); metas.append(m[m.kind == "S"])
M = pd.concat(metas, ignore_index=True)
res = {}; tab = []
_psf = {}
for filt, g in M.groupby("filt"):
    g = g.sample(min(len(g), 300), random_state=1).sort_values("shard")
    chi = {s: [] for s in GRID}
    for sh, gg in g.groupby("shard"):
        z = np.load(sh + ".npz")
        for r in gg.itertuples():
            if r.psf not in _psf:
                zz = np.load(WORK + "/crds/" + r.psf.replace(".asdf", ".npz")); _psf[r.psf] = (zz["grid"], zz["px"], zz["py"])
            psf = PSF(*_psf[r.psf], r.xdet, r.ydet)
            d, e, b = z["data"][r.i].astype(float), z["err"][r.i].astype(float), z["bad"][r.i].astype(bool)
            for s in GRID:
                o = analyse(psf, d, e, b, 48.0, 48.0, rid=2.0, sys=s, do_close=False, wide_sn=1e9)
                if o["ok"] and o["nbad_core"] == 0 and o["sn"] > 100 and "chi2_1" in o:
                    chi[s].append(o["chi2_1"] / o["n_1"])
    med = np.array([np.median(chi[s]) if len(chi[s]) > 20 else np.nan for s in GRID])
    n = len(chi[GRID[0]])
    if np.isfinite(med).all():
        if med[-1] > 1: sv = GRID[-1]
        elif med[0] < 1: sv = GRID[0]
        else: sv = float(np.interp(1.0, med[::-1], GRID[::-1]))
    else:
        sv = None
    res[filt] = sv
    tab.append(dict(filt=filt, n_stars=n, s=sv, **{"med_chi2n_s%.3f" % s: m for s, m in zip(GRID, med)}))
    print(filt, n, "s =", sv, np.round(med, 2), flush=True)
vals = [v for v in res.values() if v]
res["default"] = float(np.median(vals)) if vals else 0.05
for k in list(res):
    if res[k] is None: res[k] = res["default"]
json.dump(res, open(out, "w"), indent=1); pd.DataFrame(tab).to_csv(out.replace(".json", ".csv"), index=False)
print(res)
