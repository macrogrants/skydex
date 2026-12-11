"""Pixel-level check of two-epoch candidates: for each candidate download ONE night-1 and ONE night-2 F146 cal image
(the reference exposures of the candidate's night-1 and night-2 light-curve units), keep 101x101 px cutouts, delete the
images, and measure the candidate relative to the same comparison stars on both nights with fixed-position
r = 3.66 px (0.4") apertures and a local sky annulus.
Input csv columns: id, field, det1, i1, det2, i2  (i1/i2 = star index in lc/f{field}_n1_{det1}.npz / f{field}_n2_{det2}.npz)
Output: work/bulge/pixel/te_<id>.png, te_<id>_cut.npz and a results csv.
Usage: 18_pixel2.py <in.csv> <out.csv>"""
import os, sys, warnings, importlib, numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
P10 = importlib.import_module("10_pixel")
warnings.simplefilter("ignore")
PIX = P10.PIX; HALF = P10.HALF
R_AP = 0.4 / 0.11


def phot(cut, xs, ys):
    img = cut["data"].astype(float)
    out = []
    for x, y in zip(xs, ys):
        s = P10.sky(img, x, y)
        out.append(P10.aper(img - s, x, y, R_AP))
    return np.array(out)


def main(inp, outp):
    T = pd.read_csv(inp)
    jobs = {}
    Z = {}
    for r in T.itertuples():
        for n, det, i in ((1, r.det1, r.i1), (2, r.det2, r.i2)):
            u = f"f{r.field}_n{n}_{det}"
            if u not in Z:
                Z[u] = np.load(os.path.join(LC, u + ".npz"))
            z = Z[u]
            exp = str(z["exp"][int(z["iref"])])
            jobs.setdefault((exp, det), []).append((r.id, n, u, int(i), float(z["x"][int(i)]), float(z["y"][int(i)])))
    cuts = {}

    def work(k):
        exp, det = k
        cs = P10.fetch_cuts(exp, det, [(j[4], j[5]) for j in jobs[k]])
        return k, cs
    with ThreadPoolExecutor(2) as ex:
        for k, cs in ex.map(work, list(jobs)):
            for j, (cut, (ix, iy)) in zip(jobs[k], cs):
                cuts[(j[0], j[1])] = dict(cut=cut, ix=ix, iy=iy, unit=j[2], star=j[3], exp=k[0], det=k[1])
            print("fetched", k, flush=True)
    rows = []
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    for r in T.itertuples():
        c1, c2 = cuts[(r.id, 1)], cuts[(r.id, 2)]
        res = dict(id=r.id, exp1=c1["exp"], det1=c1["det"], exp2=c2["exp"], det2=c2["det"])
        info = {}
        for n, c in ((1, c1), (2, c2)):
            z = Z[c["unit"]]
            x = z["x"] - (c["ix"] - HALF); y = z["y"] - (c["iy"] - HALF)
            m = (x > 20) & (x < 2 * HALF - 20) & (y > 20) & (y < 2 * HALF - 20)
            idx = np.nonzero(m)[0]
            info[n] = dict(idx=idx, x=x[idx], y=y[idx], ra=z["ra"][idx], dec=z["dec"][idx], flux=np.nanmedian(z["aper04_flux"][idx], 1), star=c["star"])
        a, b = info[1], info[2]
        c0 = np.cos(np.radians(-29.4))
        # remove the mean sky offset between the two units' coordinates using the target itself
        t1 = np.nonzero(a["idx"] == a["star"])[0]; t2 = np.nonzero(b["idx"] == b["star"])[0]
        if not len(t1) or not len(t2):
            res["status"] = "target too close to cutout edge"; rows.append(res); continue
        t1 = t1[0]; t2 = t2[0]
        dra = b["ra"][t2] - a["ra"][t1]; dde = b["dec"][t2] - a["dec"][t1]
        tr = cKDTree(np.c_[(b["ra"] - dra) * c0, b["dec"] - dde])
        d, j = tr.query(np.c_[a["ra"] * c0, a["dec"]], distance_upper_bound=0.12 / 3600)
        ok = np.isfinite(d)
        i1 = np.nonzero(ok)[0]; i2 = j[ok]
        f1 = phot(c1["cut"], a["x"][i1], a["y"][i1]); f2 = phot(c2["cut"], b["x"][i2], b["y"][i2])
        ft = b["flux"][t2]
        comp = (i1 != t1) & np.isfinite(f1) & np.isfinite(f2) & (f1 > 0) & (f2 > 0) & (b["flux"][i2] > 0.25 * ft) & (b["flux"][i2] < 10 * ft)
        kt = np.nonzero(i1 == t1)[0]
        if comp.sum() < 3 or not len(kt):
            res["status"] = f"only {int(comp.sum())} comparison stars"; rows.append(res); continue
        kt = kt[0]
        dmc = 2.5 * np.log10(f2[comp] / f1[comp])           # comparison stars: night-2 minus night-1 instrumental brightening
        zp = np.median(dmc); sc = 1.4826 * np.median(np.abs(dmc - zp))
        dmt = 2.5 * np.log10(f2[kt] / f1[kt]) - zp if f1[kt] > 0 and f2[kt] > 0 else np.nan
        res.update(status="ok", ncomp=int(comp.sum()), dm_pixel=dmt, comp_scatter=sc, dm_pixel_err=sc * np.sqrt(1 + 1 / comp.sum()),
                   dm_catalog=getattr(r, "dm_aper04", np.nan), ndq1=int((c1["cut"]["dq"][HALF - 3:HALF + 4, HALF - 3:HALF + 4] != 0).sum()),
                   ndq2=int((c2["cut"]["dq"][HALF - 3:HALF + 4, HALF - 3:HALF + 4] != 0).sum()))
        rows.append(res)
        fig, ax = plt.subplots(1, 3, figsize=(10.5, 3.6))
        for k, (c, lab) in enumerate(((c1, "night 1 (2026-09-15)"), (c2, "night 2 (2026-09-29/30)"))):
            im = c["cut"]["data"][HALF - 20:HALF + 21, HALF - 20:HALF + 21]
            v = np.nanpercentile(im, [20, 99.7])
            ax[k].imshow(im, origin="lower", cmap="gray", vmin=v[0], vmax=v[1]); ax[k].set_title(f"{lab}\n{c['exp'][-9:]} {c['det']}", fontsize=8)
            ax[k].plot([20], [20], "o", mfc="none", mec="r", ms=14, mew=0.8); ax[k].set_xticks([]); ax[k].set_yticks([])
        ax[2].hist(dmc, bins=15, color="0.6"); ax[2].axvline(zp + dmt, color="r"); ax[2].axvline(zp, color="k", ls=":")
        ax[2].set_xlabel("instrumental 2.5 log10(night2/night1)"); ax[2].set_title(f"{r.id}: dm_pixel={dmt:+.3f} +- {res['dm_pixel_err']:.3f}\n(catalog {res['dm_catalog']:+.3f}; {comp.sum()} comparison stars)", fontsize=8)
        fig.tight_layout(); fig.savefig(os.path.join(PIX, f"te_{r.id}.png"), dpi=80); plt.close(fig)
        np.savez_compressed(os.path.join(PIX, f"te_{r.id}_cut.npz"), n1=c1["cut"]["data"], n2=c2["cut"]["data"], dq1=c1["cut"]["dq"], dq2=c2["cut"]["dq"])
    R = pd.DataFrame(rows); R.to_csv(outp, index=False)
    print(R.round(3).to_string())


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
