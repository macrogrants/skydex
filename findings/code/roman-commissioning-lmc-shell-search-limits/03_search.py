import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
"""Frozen ring/annulus matched-filter search (RULES.md section 2) on retained
binned tiles, with controls C1 inverted, C2 block-shuffled, C3 rotated-180,
C4 rolled (section 3). Usage: 03_search.py <parity 0|1>"""
import csv, sys
import numpy as np
from scipy import ndimage
from scipy.signal import fftconvolve

BIN_AS = 20 * 0.05495286556586298  # 20 native pix * 0.05495 arcsec = 1.099 arcsec
RADII = [12.0, 18.0, 27.0, 40.0, 60.0]
ZMIN, SMIN = 10.0, 0.020

def annulus_kernel(rin_as, rout_as):
    outer = int(math_ceil(rout_as / BIN_AS))
    yy, xx = np.mgrid[-outer:outer+1, -outer:outer+1]
    r = np.hypot(xx, yy) * BIN_AS
    k = ((r >= rin_as) & (r <= rout_as)).astype(np.float64)
    return k

def math_ceil(x):
    import math as _m
    return int(_m.ceil(x))

def filtered(data, valid, R):
    w_as = max(3.0, 0.30 * R)
    kr = annulus_kernel(R - w_as/2, R + w_as/2)
    kb = annulus_kernel(1.35*R, 1.85*R)
    x = np.where(valid, data, 0.0)
    v = valid.astype(np.float64)
    def mean(k):
        num = fftconvolve(x, k, mode="same")
        den = fftconvolve(v, k, mode="same")
        with np.errstate(invalid="ignore", divide="ignore"):
            return np.where(den > 0, num/np.maximum(den, 1e-12), np.nan), den/k.sum()
    rm, rf = mean(kr)
    bm, bf = mean(kb)
    return rm - bm, rf, bf

def find_peaks(S, z, rf, bf, R, wcs):
    ok = np.isfinite(S) & np.isfinite(z) & (rf >= 0.85) & (bf >= 0.85)
    margin_bins = int(np.ceil(1.95 * R / BIN_AS))
    ok[:margin_bins,:] = False; ok[-margin_bins:,:] = False
    ok[:,:margin_bins] = False; ok[:,-margin_bins:] = False
    cand = ok & (z >= ZMIN) & (S >= SMIN)
    # local maxima 3x3 in z among candidates
    mx = ndimage.maximum_filter(np.where(ok, z, -np.inf), size=3)
    cand &= (z == mx)
    ys, xs = np.nonzero(cand)
    order = np.argsort(-z[ys, xs])
    supp = []
    out = []
    rad_bins = R / BIN_AS
    for i in order:
        y, x = int(ys[i]), int(xs[i])
        if any((y-sy)**2 + (x-sx)**2 < (0.5*rad_bins)**2 for sy, sx in supp):
            continue
        supp.append((y, x))
        # binned coords -> native pixel (bin centre) -> world
        nx, ny = x*20+10, y*20+10
        ra, dec = wcs.pixel_to_world_values(nx, ny)
        out.append(dict(bin_x=x, bin_y=y, ra=float(ra), dec=float(dec),
                        S=float(S[y, x]), z=float(z[y, x]),
                        ring_frac=float(rf[y, x]), bg_frac=float(bf[y, x])))
    return out

def make_wcs(d):
    from astropy.wcs import WCS
    w = WCS(naxis=2)
    w.wcs.cd = d["wcs_cd"]; w.wcs.crpix = d["wcs_crpix"]; w.wcs.crval = d["wcs_crval"]
    w.wcs.ctype = ["TAN", "TAN"]
    return w

def run_variant(raw, valid, variant, cell_seed, wcs):
    peaks_all = []
    if variant == "real":
        med = np.nanmedian(np.where(valid, raw, np.nan))
        data = np.clip(np.where(valid, raw - med, 0.0), -1.0, 20.0)
        val = valid.copy()
    elif variant == "inverted":
        med = np.nanmedian(np.where(valid, raw, np.nan))
        data = np.clip(np.where(valid, -(raw - med), 0.0), -20.0, 20.0)
        val = valid.copy()
    elif variant == "rot180":
        med = np.nanmedian(np.where(valid, raw, np.nan))
        data = np.clip(np.where(valid, raw - med, 0.0), -1.0, 20.0)[::-1, ::-1].copy()
        val = valid[::-1, ::-1].copy()
    elif variant == "rolled":
        med = np.nanmedian(np.where(valid, raw, np.nan))
        data = np.clip(np.where(valid, raw - med, 0.0), -1.0, 20.0)
        data = np.roll(data, shift=(120, 170), axis=(0, 1)); val = np.roll(valid, shift=(120, 170), axis=(0, 1))
    elif variant == "blockshuffle":
        med = np.nanmedian(np.where(valid, raw, np.nan))
        data = np.clip(np.where(valid, raw - med, 0.0), -1.0, 20.0)
        rng = np.random.default_rng(20261212 + cell_seed)
        nb = 10  # 250/25
        blocks_d = data.reshape(nb, 25, nb, 25)
        blocks_v = valid.reshape(nb, 25, nb, 25)
        perm = rng.permutation(nb*nb)
        bd = np.empty_like(blocks_d); bv = np.empty_like(blocks_v)
        src_d = blocks_d.reshape(nb*nb, 25, 25); src_v = blocks_v.reshape(nb*nb, 25, 25)
        bd.reshape(nb*nb, 25, 25)[:] = src_d[perm]; bv.reshape(nb*nb, 25, 25)[:] = src_v[perm]
        data = bd.reshape(250, 250); val = bv.reshape(250, 250)
    else:
        raise ValueError(variant)
    for R in RADII:
        S, rf, bf = filtered(data, val, R)
        okv = np.isfinite(S) & (rf >= 0.85) & (bf >= 0.85)
        margin = int(np.ceil(1.95*R/BIN_AS))
        okv[:margin,:] = False; okv[-margin:,:] = False; okv[:,:margin] = False; okv[:,-margin:] = False
        vals = S[okv]
        if vals.size < 100:
            continue
        sigma = 1.4826 * np.median(np.abs(vals - np.median(vals)))
        if sigma <= 0:
            continue
        z = S / sigma
        for p in find_peaks(S, z, rf, bf, R, wcs):
            p.update(variant=variant, radius_as=R, sigma=float(sigma))
            peaks_all.append(p)
    return peaks_all

def main():
    parity = int(sys.argv[1])
    files = sorted(os.listdir("work/muse_snr/tiles"))
    files = [f for i, f in enumerate(files) if i % 2 == parity]
    variants = ["real", "inverted", "blockshuffle", "rot180", "rolled"]
    allrows = []
    for idx, fn in enumerate(files):
        d = np.load(f"work/muse_snr/tiles/{fn}", allow_pickle=True)
        raw = np.array(d["data"], dtype=np.float64)
        valid = np.array(d["valid"], dtype=bool)
        wcs = make_wcs(d)
        cell = str(d["cell"])
        for v in variants:
            for p in run_variant(raw, valid, v, idx*2+parity, wcs):
                p.update(cell=cell, visit=str(d["visit"]))
                allrows.append(p)
        print(f"[{parity} {idx}] {cell} done, rows so far {len(allrows)}", flush=True)
    out = f"work/muse_snr/candidates_parity{parity}.csv"
    fields = ["cell","visit","variant","radius_as","ra","dec","bin_x","bin_y","S","z","sigma","ring_frac","bg_frac"]
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader()
        for r in allrows: w.writerow({k: r.get(k, "") for k in fields})
    print("wrote", out, len(allrows))

if __name__ == "__main__":
    main()
