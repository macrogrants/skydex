import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np
import pandas as pd

BIN = 0.1
GRID_MIN = -10.0
NGRID = 200
PM_CENTRES = np.arange(-32.0, 33.0, 2.0)  # 33 centres, box width 4
ANGLES = np.arange(0.0, 180.0, 15.0)
LENGTHS = (2.0, 4.0)
WIDTHS = (0.2, 0.4)


def tangent(ra, dec, ra0, dec0):
    x = ((np.asarray(ra, float) - ra0 + 180.0) % 360.0 - 180.0) * np.cos(np.radians(dec0))
    y = np.asarray(dec, float) - dec0
    return x, y


def untangent(x, y, ra0, dec0):
    dec = dec0 + np.asarray(y, float)
    ra = (ra0 + np.asarray(x, float) / np.cos(np.radians(dec0))) % 360.0
    return ra, dec


def rotate(x, y, theta_deg):
    t = np.radians(theta_deg)
    u = x * np.cos(t) + y * np.sin(t)
    v = -x * np.sin(t) + y * np.cos(t)
    return u, v


def unrotate(u, v, theta_deg):
    t = np.radians(theta_deg)
    x = u * np.cos(t) - v * np.sin(t)
    y = u * np.sin(t) + v * np.cos(t)
    return x, y


def grid_hist(u, v):
    iu = np.floor((u - GRID_MIN) / BIN).astype(np.int64)
    iv = np.floor((v - GRID_MIN) / BIN).astype(np.int64)
    ok = (iu >= 0) & (iu < NGRID) & (iv >= 0) & (iv < NGRID)
    flat = iu[ok] * NGRID + iv[ok]
    h = np.bincount(flat, minlength=NGRID * NGRID).reshape(NGRID, NGRID)
    return h


def integral(h):
    ii = np.zeros((h.shape[0] + 1, h.shape[1] + 1), dtype=np.int64)
    ii[1:, 1:] = np.cumsum(np.cumsum(h, axis=0), axis=1)
    return ii


def window_sums(ii, lb, wb):
    return ii[lb:, wb:] - ii[:-lb, wb:] - ii[lb:, :-wb] + ii[:-lb, :-wb]


def strip_arrays(ii, lb, wb):
    """Return main,left,right window-sum arrays for v-origins wb..NGRID-2*wb."""
    w = window_sums(ii, lb, wb)
    main = w[:, wb:NGRID - 2 * wb + 1]
    left = w[:, 0:NGRID - 3 * wb + 1]
    right = w[:, 2 * wb:NGRID - wb + 1]
    return main, left, right


def coverage_arrays(occ_ii, lb, wb):
    m, l, r = strip_arrays(occ_ii, lb, wb)
    area = float(lb * wb)
    return m / area, l / area, r / area


def pm_bin_indices(pmra, pmdec):
    """Return (order, starts) mapping bin key b_ra*33+b_dec -> row indices.

    Bins: centres PM_CENTRES, box [c-2, c+2). Each star enters bins
    {b0, b0+1} per axis where b0=floor((pm-c0)/2), clipped to valid range.
    """
    def base(pm):
        return np.floor((pm - PM_CENTRES[0]) / 2.0).astype(np.int64)

    bra = base(pmra)
    bdec = base(pmdec)
    keys = []
    idxs = []
    n = len(pmra)
    allidx = np.arange(n)
    for dra in (0, 1):
        for ddec in (0, 1):
            a = bra + dra
            b = bdec + ddec
            ok = (a >= 0) & (a < len(PM_CENTRES)) & (b >= 0) & (b < len(PM_CENTRES))
            keys.append((a[ok] * len(PM_CENTRES) + b[ok]).astype(np.int64))
            idxs.append(allidx[ok])
    keys = np.concatenate(keys) if keys else np.array([], dtype=np.int64)
    idxs = np.concatenate(idxs) if idxs else np.array([], dtype=np.int64)
    order = np.argsort(keys, kind="stable")
    skeys = keys[order]
    sidx = idxs[order]
    starts = np.searchsorted(skeys, np.arange(len(PM_CENTRES) ** 2 + 1))
    return sidx, starts


def shuffle_pm(x, y, pmra, pmdec, seed):
    """Permute PM pairs within 1deg x 1deg tangent-plane strata."""
    rng = np.random.default_rng(seed)
    ix = np.floor(x + 10.0).astype(np.int64)
    iy = np.floor(y + 10.0).astype(np.int64)
    key = ix * 1000 + iy
    order = np.argsort(key, kind="stable")
    skey = key[order]
    pra = np.array(pmra, dtype=float)
    pdec = np.array(pmdec, dtype=float)
    new_ra = pra.copy()
    new_dec = pdec.copy()
    bounds = np.flatnonzero(np.r_[True, skey[1:] != skey[:-1], True])
    nsmall = 0
    for a, b in zip(bounds[:-1], bounds[1:]):
        seg = order[a:b]
        if len(seg) < 10:
            nsmall += len(seg)
            continue
        perm = rng.permutation(len(seg))
        new_ra[seg] = pra[seg[perm]]
        new_dec[seg] = pdec[seg[perm]]
    return new_ra, new_dec, int(nsmall), int(len(bounds) - 1)
