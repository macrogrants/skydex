import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import re, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import sys
sys.path.insert(0, "code/muse_bcgenvelope")
import l3io

PS_ARCSEC = 0.055
SB_FACTOR = 1e15 / (206265.0 ** 2)
SP = 10
CORE_R = 12.0  # arcsec; sources inside are not masked, r<CORE_R excluded from bins

def parse_wcsinfo(y):
    i = y.find("\n    wcsinfo:")
    if i < 0:
        i = y.find("wcsinfo:")
    seg = y[i:i + 4000]
    def f(name):
        return float(re.search(rf"\b{name}: ([-+0-9.eE]+)", seg).group(1))
    m = re.search(r"rotation_matrix:\s*-\s*\[([^\]]*)\]\s*-\s*\[([^\]]*)\]", seg)
    pc = np.array([[float(v) for v in m.group(1).split(",")], [float(v) for v in m.group(2).split(",")]])
    return (f("ra_ref"), f("dec_ref"), f("x_ref"), f("y_ref"), f("pixel_scale_ref"),
            float(pc[0, 0]), float(pc[0, 1]), float(pc[1, 0]), float(pc[1, 1]))

def pix2world(x, yv, W):
    ra0, dec0, xr, yr, ps, a, b, c, d = W
    pc = np.array([[a, b], [c, d]])
    d0 = np.radians(dec0); cd = np.radians(ps)
    u = pc @ np.vstack([np.atleast_1d(np.asarray(x, float).ravel()) - xr,
                        np.atleast_1d(np.asarray(yv, float).ravel()) - yr])
    xi, eta = cd * u[0], cd * u[1]
    rho = np.hypot(xi, eta); cc = np.arctan(rho)
    dec = np.arcsin(np.cos(cc) * np.sin(d0) + np.where(rho > 0, eta * np.sin(cc) * np.cos(d0) / np.maximum(rho, 1e-30), 0))
    ra = np.radians(ra0) + np.arctan2(xi * np.sin(cc), rho * np.cos(d0) * np.cos(cc) - eta * np.sin(d0) * np.sin(cc))
    return (np.degrees(ra) % 360).reshape(np.shape(x)), np.degrees(dec).reshape(np.shape(x))

def world2pix(ra, dec, W):
    ra0, dec0, xr, yr, ps, a, b, c, d = W
    pc = np.array([[a, b], [c, d]])
    d0 = np.radians(dec0); cd = np.radians(ps)
    r = np.radians(np.atleast_1d(np.asarray(ra, float))); dd = np.radians(np.atleast_1d(np.asarray(dec, float)))
    dra = (r - np.radians(ra0) + np.pi) % (2 * np.pi) - np.pi
    den = np.sin(dd) * np.sin(d0) + np.cos(dd) * np.cos(d0) * np.cos(dra)
    xi = np.cos(dd) * np.sin(dra) / den
    eta = (np.sin(dd) * np.cos(d0) - np.cos(dd) * np.sin(d0) * np.cos(dra)) / den
    u = np.linalg.inv(pc) @ np.vstack([xi / cd, eta / cd])
    return u[0] + xr, u[1] + yr

def mask_radius(m):
    if m < 17: return 20.0
    if m < 18: return 12.0
    if m < 19: return 8.0
    if m < 20: return 5.0
    if m < 21: return 3.0
    if m < 22: return 2.0
    if m < 24: return 1.2
    return 0.8

def build_tile(key, merged, bcg_centres):
    """Fetch data block, build mask (excluding sources within CORE_R of any
    BCG centre), bin 10x10 to superpixels. Returns dict of 500x500 arrays."""
    y, offs, fb, size = l3io.header(key)
    W = parse_wcsinfo(y)
    img = l3io.read_array(key, "data", hdr=(y, offs, fb, size)).astype(np.float32)
    H, Wd = img.shape
    assert (H, Wd) == (5000, 5000), img.shape
    ra_c, dec_c = float(pix2world([2499.5], [2499.5], W)[0][0]), float(pix2world([2499.5], [2499.5], W)[1][0])
    dra = (merged.ra.values - ra_c + 180) % 360 - 180
    sel = (np.abs(dra * np.cos(np.radians(dec_c))) < 0.35) & (np.abs(merged.dec.values - dec_c) < 0.35) & (merged.fl158.values > 0)
    src = merged[sel]
    # exclude sources within CORE_R of any BCG centre (central components unmasked)
    keep = np.ones(len(src), dtype=bool)
    for (bra, bdec) in bcg_centres:
        ddx = ((src.ra.values - bra + 180) % 360 - 180) * np.cos(np.radians(bdec)) * 3600.0
        ddy = (src.dec.values - bdec) * 3600.0
        keep &= ~(np.hypot(ddx, ddy) < CORE_R)
    src = src[keep]
    xs, ys = world2pix(src.ra.values, src.dec.values, W)
    mask = np.zeros((H, Wd), dtype=bool)
    for x0, y0, m in zip(xs, ys, src.m158.values):
        if not np.isfinite(x0):
            continue
        rad = mask_radius(float(m)) / PS_ARCSEC
        xi, yi = int(round(x0)), int(round(y0))
        xlo, xhi = max(0, int(xi - rad - 1)), min(Wd, int(xi + rad + 2))
        ylo, yhi = max(0, int(yi - rad - 1)), min(H, int(yi + rad + 2))
        if xlo >= xhi or ylo >= yhi:
            continue
        yy, xx = np.mgrid[ylo:yhi, xlo:xhi]
        mask[ylo:yhi, xlo:xhi] |= (xx - x0) ** 2 + (yy - y0) ** 2 <= rad ** 2
    fin = np.isfinite(img)
    unm = fin & (~mask)
    ssum = np.where(unm, img, 0.0).reshape(500, SP, 500, SP).sum(axis=(1, 3))
    ucnt = unm.reshape(500, SP, 500, SP).sum(axis=(1, 3)).astype(np.float32)
    fcnt = fin.reshape(500, SP, 500, SP).sum(axis=(1, 3)).astype(np.float32)
    mcnt = (mask & fin).reshape(500, SP, 500, SP).sum(axis=(1, 3)).astype(np.float32)
    with np.errstate(invalid="ignore", divide="ignore"):
        sp_mean = np.where(ucnt > 0, ssum / np.maximum(ucnt, 1), np.nan)
    sp_sb = (sp_mean * SB_FACTOR).astype(np.float32)
    sp_fin = (fcnt / 100.0).astype(np.float32)
    sp_mask = (mcnt / 100.0).astype(np.float32)
    del img, mask, fin, unm
    cx = (np.arange(500) * SP + 4.5).astype(float)
    XX, YY = np.meshgrid(cx, cx)
    ra_sp, dec_sp = pix2world(XX.ravel(), YY.ravel(), W)
    return dict(sb=sp_sb, fin=sp_fin, maskf=sp_mask,
                ra=ra_sp.reshape(500, 500).astype(np.float32),
                dec=dec_sp.reshape(500, 500).astype(np.float32), ra_c=ra_c, dec_c=dec_c)

def tangent(ra, dec, ra0, dec0):
    dra = (np.asarray(ra, float) - ra0 + 180) % 360 - 180
    return dra * np.cos(np.radians(dec0)) * 3600.0, (np.asarray(dec, float) - dec0) * 3600.0

def weighted_median(vals, wts):
    if len(vals) == 0:
        return np.nan
    o = np.argsort(vals)
    v = np.asarray(vals)[o]; w = np.asarray(wts)[o]
    cw = np.cumsum(w)
    return float(v[np.searchsorted(cw, 0.5 * cw[-1])])

BINS_BASE = [12, 20, 30, 45, 65, 90, 125, 170, 230]
BINS_ABELL = [12, 20, 30, 45, 65, 90, 125, 170, 230, 310, 420]
ANN_OTHER = (280.0, 400.0)
ANN_ABELL = (420.0, 600.0)
RING_OTHER = 500.0
RING_ABELL = 700.0
SIMBAD_BCG_ABELL = (52.737216, -52.470283)

def bins_for(is_abell):
    return BINS_ABELL if is_abell else BINS_BASE

def ann_for(is_abell):
    return ANN_ABELL if is_abell else ANN_OTHER
