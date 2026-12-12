"""Independent-data check of a candidate's residual segments: the same sky cell observed by another program.
usage: 12_indep.py <prog> <cell> <idx> <prog2> <filter> <nvisits> <out_prefix> <seg:name,...>
The geometry (centre, axis ratio, angle) and the segment footprints come from the search program's stack; the other program's
per-visit coadds of the same standard-grid cell are read (data block only), the same elliptical-annulus median model is
subtracted with that geometry, and the flux in each footprint is measured per visit and in their mean.
Waits until the 1-minute load is below 50 before fetching anything."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, time, warnings
import numpy as np, pandas as pd
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lenslib as L, l3io
warnings.filterwarnings("ignore")


def main():
    prog, cell, idx, prog2, filt, nv, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4], sys.argv[5], int(sys.argv[6]), sys.argv[7]
    names = dict((int(k), v) for k, v in (p.split(":") for p in sys.argv[8].split(",")))
    while float(open("/proc/loadavg").read().split()[0]) >= 50:
        time.sleep(30)
    z = np.load("work/lens/cut/%s/%s.npz" % (prog, cell), allow_pickle=True)
    filts = [str(f) for f in z["filts"]]; t = pd.DataFrame(z["tab"]).iloc[idx]
    a = L.analyze(z["cut"][idx], filts, keep_maps=True); g = a["geom"]; lab = a["lab"]
    c1 = pd.read_csv("work/lens/cells_%s_all.csv" % prog) if os.path.exists("work/lens/cells_%s_all.csv" % prog) else pd.read_csv("work/lens/cells_%s.csv" % prog)
    c1 = c1[(c1.cell == cell) & (c1.vparity == -1)]
    c2 = pd.read_csv("work/lens/cells_%s.csv" % prog2)
    c2 = c2[(c2.cell == cell) & (c2.filt == filt) & (c2.vparity == -1)].sort_values("nmem", ascending=False).head(nv)
    assert len(c2) and (c2.x0.iloc[0], c2.y0.iloc[0]) == (c1.x0.iloc[0], c1.y0.iloc[0]), "cell grids differ"
    xi, yi = int(round(t.x)), int(round(t.y)); H = L.HS
    stamps, log = [], []
    for _, r in c2.iterrows():
        d = l3io.read_array(r.key, "data", size=int(r["size"]))
        st = np.array(d[yi - H: yi + H + 1, xi - H: xi + H + 1], dtype=np.float64); del d
        stamps.append(st); log.append("visit %s: %d exposures (%s)" % (r.visit, r.nmem, r.members.split(";")[0]))
    stamps.append(np.nanmean(stamps, axis=0)); labels = ["visit %s" % v for v in c2.visit] + ["mean of %d visits" % len(c2)]
    rows = []; tiles = []
    for st, nm in zip(stamps, labels):
        m = L.model_resid(st, g)
        tiles.append(np.clip((np.nan_to_num(m["res"] / m["so"]) + 3) / 11, 0, 1))
        for j, sname in names.items():
            s = a["segs"][j]
            py, px = int(round(a["yc"] + s["y"])), int(round(a["xc"] + s["x"]))
            yy, xx = np.nonzero(lab > 0); k = lab[yy, xx][np.argmin((yy - py) ** 2 + (xx - px) ** 2)]
            mk = lab == k
            assert abs(mk.sum() - s["npix"]) <= 1, (mk.sum(), s["npix"])
            fl = m["res"][mk].sum(); er = np.sqrt((m["sig"][mk] ** 2).sum() * m["fc"])
            # same footprint turned by 90, 180 and 270 degrees about the galaxy centre, as a local control
            ctl = []
            for q in (1, 2, 3):
                yr, xr = np.nonzero(mk); dy, dx = yr - a["yc"], xr - a["xc"]
                for _ in range(q):
                    dy, dx = dx, -dy
                y2, x2 = np.round(a["yc"] + dy).astype(int), np.round(a["xc"] + dx).astype(int)
                ctl.append(m["res"][y2, x2].sum() / er)
            rows.append(dict(data=nm, seg=j, name=sname, npix=int(mk.sum()), nJy=fl * L.NJY, err=er * L.NJY, sn=fl / er,
                             ab=31.4 - 2.5 * np.log10(fl * L.NJY) if fl > 0 else np.nan, sn_rot90=ctl[0], sn_rot180=ctl[1], sn_rot270=ctl[2],
                             nJy_search_stack=s.get("f_" + filt, np.nan), err_search_stack=s.get("e_" + filt, np.nan)))
    df = pd.DataFrame(rows).round(3); df.to_csv(out + ".csv", index=False)
    with open(out + ".txt", "w") as f:
        f.write("independent check: program %s %s, cell %s, target at x %.1f y %.1f (geometry and footprints from program %s)\n" % (prog2, filt, cell, t.x, t.y, prog))
        f.write("search-program exposures in this cell: %s\n" % "; ".join(sorted(set(m.split("_")[2] + " " + m.split("_")[0] for mm in c1.members for m in mm.split(";")))[:12]))
        f.write("\n".join(log) + "\n" + df.to_string() + "\n")
    print(open(out + ".txt").read())
    C = 60; row = np.hstack([tl[H - C:H + C + 1, H - C:H + C + 1][::-1] for tl in tiles])
    Image.fromarray((row * 255).astype(np.uint8)).resize((row.shape[1] * 3, row.shape[0] * 3), Image.BICUBIC).save(out + ".png")


if __name__ == "__main__":
    main()
