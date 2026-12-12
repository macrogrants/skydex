"""Stage A: per sky cell, stack the visit coadds per filter (full stack and two independent half-stacks A/B of alternating
visits), detect bright extended galaxies on the detection filter, and save small cutouts in every filter.
Only the `data` block of each coadd is read (HTTP range request); nothing large is kept on disk.

usage: 02_extract.py <prog> <detfilt> <filters,comma> <worker_index> <n_workers> [maxcells]
out:   work/lens/cut/<prog>/<cell>.npz   (cutouts [ntarget, nfilt, 3(full,A,B), S, S] float32; table; PSF stamps)
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, time, json, traceback
import numpy as np, pandas as pd
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import l3io

NJY = 71.05           # nJy per (MJy/sr x 0.055" pixel); checked against catalogue aperture fluxes (ratio 71.0)
PIX = 0.055
HS = 80               # cutout half size (161 px = 8.9")
BLK = 125             # noise block (px)
BGB = 500             # background block (px)
MAGLIM = float(os.environ.get("LENS_MAGLIM", 21.0))         # stage-A limit on the detection-filter magnitude in a 1.5" radius aperture (looser than the final cut)
CONC_MIN = float(os.environ.get("LENS_CONCMIN", 0.0))
CONC_MAX = float(os.environ.get("LENS_CONCMAX", 0.62))       # stage-A limit on f(r<0.3")/f(r<1.5") (stars ~0.8); final cut is applied in stage B
EDGE = 100            # unique-tile margin (cells overlap by 200 px)


def pix2sky(x, y, w):
    xi = np.radians(-(x - w["x0"]) * w["pixel_scale"]); eta = np.radians((y - w["y0"]) * w["pixel_scale"])
    a0, d0 = np.radians(w["ra_proj"]), np.radians(w["dec_proj"])
    den = np.cos(d0) - eta * np.sin(d0)
    ra = a0 + np.arctan2(xi, den)
    dec = np.arctan2((np.sin(d0) + eta * np.cos(d0)) * np.cos(ra - a0), den)
    return np.degrees(ra) % 360, np.degrees(dec)


def block_stat(a, b, fn):
    n = a.shape[0] // b
    v = a[: n * b, : n * b].reshape(n, b, n, b).swapaxes(1, 2).reshape(n, n, b * b)
    with np.errstate(all="ignore"):
        return fn(v)


def prep(a):
    """background-subtract one visit coadd and return (image, weight map)."""
    a = a.astype(np.float32, copy=True)
    sub = a[::4, ::4]
    def med(v):
        return np.nanmedian(v, axis=2)
    bg = block_stat(sub, BGB // 4, med)                     # 10x10 blocks of 500 px
    gmed = np.nanmedian(bg) if np.isfinite(bg).any() else 0.0
    bg = np.where(np.isfinite(bg), bg, gmed)
    bgf = ndimage.zoom(bg, a.shape[0] / bg.shape[0], order=1, mode="nearest").astype(np.float32)
    a -= bgf
    def mad(v):
        m = np.nanmedian(v, axis=2, keepdims=True)
        s = 1.4826 * np.nanmedian(np.abs(v - m), axis=2)
        frac = np.isfinite(v).mean(axis=2)
        return np.where(frac > 0.3, s, np.nan)
    sg = block_stat(a[::2, ::2], BLK // 2, mad)      # every other pixel (speed); 40x40 blocks of 124 px, mapped onto 125 px blocks
    w = 1.0 / sg ** 2
    w[~np.isfinite(w)] = 0
    wf = np.repeat(np.repeat(w, BLK, 0), BLK, 1).astype(np.float32)
    good = np.isfinite(a)
    wf[~good] = 0
    a[~good] = 0
    return a, wf


def stack_filter(keys, fut=None):
    """keys sorted by visit. returns dict full/A/B -> (image, weight). fut: optional dict key -> Future of l3io.fetch_raw"""
    acc = {"A": None, "B": None}
    for i, k in enumerate(keys):
        try:
            if fut is not None and k in fut:
                a = l3io.decode(fut.pop(k).result())
            else:
                a = l3io.read_array(k, "data")
        except Exception as e:
            print("  read failed", k, repr(e)[:100], flush=True); continue
        a, w = prep(a)
        h = "A" if i % 2 == 0 else "B"
        if acc[h] is None:
            acc[h] = [a * w, w]
        else:
            acc[h][0] += a * w; acc[h][1] += w
        del a, w
    out = {}
    if acc["A"] is None and acc["B"] is None:
        return None
    for h in ("A", "B"):
        if acc[h] is None:
            acc[h] = [np.zeros((5000, 5000), np.float32), np.zeros((5000, 5000), np.float32)]
    sw = acc["A"][1] + acc["B"][1]
    with np.errstate(all="ignore"):
        out["full"] = (np.where(sw > 0, (acc["A"][0] + acc["B"][0]) / sw, np.nan).astype(np.float32), sw)
        for h in ("A", "B"):
            out[h] = (np.where(acc[h][1] > 0, acc[h][0] / acc[h][1], np.nan).astype(np.float32), acc[h][1])
    return out


def aper(img, x, y, r):
    R = int(np.ceil(r)) + 1
    xi, yi = int(round(x)), int(round(y))
    s = img[yi - R: yi + R + 1, xi - R: xi + R + 1]
    yy, xx = np.mgrid[-R: R + 1, -R: R + 1]
    m = (xx - (x - xi)) ** 2 + (yy - (y - yi)) ** 2 <= r * r
    return np.nansum(s[m]), np.isfinite(s[m]).mean()


def detect(img, w):
    sn = np.nan_to_num(img) * np.sqrt(w)
    sm = ndimage.gaussian_filter(np.nan_to_num(img), 2.0)
    mx = ndimage.maximum_filter(sm, size=27)
    pk = (sm == mx) & (ndimage.gaussian_filter(sn, 2.0) > 3.0) & (w > 0)
    ys, xs = np.nonzero(pk)
    rows = []
    for x, y in zip(xs, ys):
        if x < EDGE or y < EDGE or x >= 5000 - EDGE or y >= 5000 - EDGE:
            continue
        # refine centroid in a 7x7 window
        s = np.nan_to_num(img[y - 3: y + 4, x - 3: x + 4]); s = np.clip(s, 0, None)
        if s.sum() <= 0:
            continue
        yy, xx = np.mgrid[-3:4, -3:4]
        xc, yc = x + (s * xx).sum() / s.sum(), y + (s * yy).sum() / s.sum()
        f15, c15 = aper(img, xc, yc, 1.5 / PIX)
        if f15 <= 0:
            continue
        mag = 31.4 - 2.5 * np.log10(f15 * NJY)
        if mag > MAGLIM + 0.3:
            continue
        f03, c03 = aper(img, xc, yc, 0.3 / PIX)
        f06, _ = aper(img, xc, yc, 0.6 / PIX)
        rows.append(dict(x=xc, y=yc, mag15=mag, conc=f03 / f15, f03=f03 * NJY, f06=f06 * NJY, f15=f15 * NJY, cov15=c15, cov03=c03))
    return pd.DataFrame(rows)


def run_cell(prog, cell, g, detf, filts, outdir):
    out = os.path.join(outdir, cell + ".npz")
    if os.path.exists(out) or os.path.exists(out + ".lock"):
        return
    open(out + ".lock", "w").close()
    t0 = time.time()
    w = g.iloc[0].to_dict()
    gd = g[g.filt == detf].sort_values("visit")
    if len(gd) == 0:
        np.savez(out, n=0); return
    # prefetch (network only) in two background threads, in processing order; CPU work stays in this thread
    from concurrent.futures import ThreadPoolExecutor
    order = list(gd.key)
    for f in filts:
        if f != detf:
            order += list(g[g.filt == f].sort_values("visit").key)
    ex = ThreadPoolExecutor(2)
    fut = {k: ex.submit(l3io.fetch_raw, k) for k in order}
    st = stack_filter(list(gd.key), fut)
    if st is None:
        return
    det = detect(*st["full"])
    stars = det[(det.conc > 0.70) & (det.mag15 > 17.0) & (det.mag15 < 20.5) & (det.cov15 > 0.999)] if len(det) else det
    tg = det[(det.mag15 < MAGLIM) & (det.conc < CONC_MAX) & (det.conc >= CONC_MIN) & (det.cov03 > 0.999) & (det.cov15 > 0.9)].reset_index(drop=True) if len(det) else det
    nt = len(tg); S = 2 * HS + 1
    cut = np.full((nt, len(filts), 3, S, S), np.nan, np.float32)
    sig = np.full((nt, len(filts), 3), np.nan, np.float32)
    nvis = np.zeros(len(filts), int)
    psf = np.full((len(filts), 41, 41), np.nan, np.float32); npsf = np.zeros(len(filts), int)
    apm = np.full((nt, len(filts)), np.nan, np.float32)

    def harvest(fi, st):
        for hi, h in enumerate(("full", "A", "B")):
            img, wt = st[h]
            for i, r in tg.iterrows():
                xi, yi = int(round(r.x)), int(round(r.y))
                cut[i, fi, hi] = img[yi - HS: yi + HS + 1, xi - HS: xi + HS + 1]
                ww = wt[yi - HS: yi + HS + 1, xi - HS: xi + HS + 1]
                ww = ww[ww > 0]
                sig[i, fi, hi] = 1 / np.sqrt(np.median(ww)) if ww.size else np.nan
        img = st["full"][0]
        for i, r in tg.iterrows():
            f, _ = aper(img, r.x, r.y, 0.6 / PIX)
            apm[i, fi] = f * NJY
        ps = []
        for _, r in stars.iterrows():
            xi, yi = int(round(r.x)), int(round(r.y))
            s = img[yi - 20: yi + 21, xi - 20: xi + 21]
            if s.shape != (41, 41) or not np.isfinite(s).all():
                continue
            # isolation: little flux outside 0.6"
            yy, xx = np.mgrid[-20:21, -20:21]
            tot = s.sum()
            if tot <= 0:
                continue
            # sub-pixel recentre by shifting
            sh = ndimage.shift(s, (yi - r.y, xi - r.x), order=3, mode="nearest")
            ps.append(sh / sh.sum())
        if len(ps) >= 2:
            psf[fi] = np.median(ps, axis=0); npsf[fi] = len(ps)
        elif len(ps) == 1:
            psf[fi] = ps[0]; npsf[fi] = 1

    for fi, f in enumerate(filts):
        if f == detf:
            s2 = st; nvis[fi] = len(gd)
        else:
            gf = g[g.filt == f].sort_values("visit")
            nvis[fi] = len(gf)
            if len(gf) == 0:
                continue
            s2 = stack_filter(list(gf.key), fut)
            if s2 is None:
                continue
        if nt:
            harvest(fi, s2)
        elif len(stars):
            harvest(fi, s2)
        del s2
    del st
    ex.shutdown(wait=False)
    if nt:
        ra, dec = pix2sky(tg.x.values, tg.y.values, w)
        tg["ra"] = ra; tg["dec"] = dec
    else:
        tg = pd.DataFrame(columns=["x", "y", "mag15", "conc", "f03", "f06", "f15", "cov15", "cov03", "ra", "dec"])
    np.savez(out + ".tmp.npz", n=nt, cut=cut, sig=sig, apm=apm, psf=psf, npsf=npsf, nvis=nvis, filts=np.array(filts), cell=cell, prog=prog,
             tab=tg.to_records(index=False), ndet=len(det), nstar=len(stars))
    os.replace(out + ".tmp.npz", out)
    try: os.remove(out + ".lock")
    except OSError: pass
    print("%s %s targets %d stars %d det %d nvis %s  %.0fs" % (prog, cell, nt, len(stars), len(det), nvis.tolist(), time.time() - t0), flush=True)


if __name__ == "__main__":
    prog, detf, filts, wi, nw = sys.argv[1], sys.argv[2], sys.argv[3].split(","), int(sys.argv[4]), int(sys.argv[5])
    maxc = int(sys.argv[6]) if len(sys.argv) > 6 else None
    d = pd.read_csv("work/lens/cells_%s.csv" % prog, dtype={"visit": str})
    d = d[d.filt.isin(filts)]
    outdir = "work/lens/cut/%s" % prog
    os.makedirs(outdir, exist_ok=True)
    cells = sorted(d.cell.unique())
    if os.path.exists("work/lens/cells_%s_use.txt" % prog):
        use = set(open("work/lens/cells_%s_use.txt" % prog).read().split())
        cells = [c for c in cells if c in use]
    cells = cells[wi::nw]
    if os.environ.get("LENS_REVERSE"):
        cells = cells[::-1]          # extra worker walking the list backwards (outputs are skip-if-exists)
    if maxc:
        cells = cells[:maxc]
    for c in cells:
        try:
            run_cell(prog, c, d[d.cell == c], detf, filts, outdir)
        except Exception:
            print("FAILED", c, flush=True); traceback.print_exc()
