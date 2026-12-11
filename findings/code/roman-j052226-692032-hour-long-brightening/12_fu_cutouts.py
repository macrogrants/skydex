#!/usr/bin/env python
"""Follow-up step 12: 121x121 pixel (13.3 arcsec) cutouts of every program-1018 exposure for the
follow-up targets (code/lmc/followup_rules.json), date B and - where the position is on a detector -
date A.  HTTP range requests only; nothing but the cutouts is stored.

Output: work/lmc/followup/cut/big_{name}_d{date}.npz with data (n,121,121) in DN/s, dq, x0, y0 (cutout
origin in detector pixels), zp (nJy per DN/s), X, Y (registered star position in detector pixels),
mjd, t_h, exp names, err.
"""
import os, sys, json, argparse
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from lcsearch import *
from calcut import fetch_cutout
from concurrent.futures import ThreadPoolExecutor

FU = os.path.join(WORK, "followup"); CUT = os.path.join(FU, "cut")
HALF = 60
RULES = json.load(open(os.path.join(os.path.dirname(__file__), "followup_rules.json")))


def locate(ra, dec, date):
    """(det, x, y, sid or -1, n_neighbours) of a sky position on a given date, from an affine fit of the
    reference stars within 30 arcsec; None if not on any detector."""
    best = None
    for det in DETS:
        ref = pd.read_parquet(os.path.join(LCDIR, f"{det}_d{date}_ref.parquet"), columns=["sid", "ra", "dec", "x_psf", "y_psf"])
        dx = (ref.ra.values - ra) * np.cos(np.radians(dec)) * 3600; dy = (ref.dec.values - dec) * 3600; r = np.hypot(dx, dy)
        m = r < 30
        if m.sum() < 30: continue
        A = np.c_[np.ones(m.sum()), dx[m], dy[m]]
        x = np.linalg.lstsq(A, ref.x_psf.values[m], rcond=None)[0][0]; y = np.linalg.lstsq(A, ref.y_psf.values[m], rcond=None)[0][0]
        if not (HALF + 5 < x < 4088 - HALF - 5 and HALF + 5 < y < 4088 - HALF - 5): continue
        k = int(np.argmin(r)); sid = int(ref.sid.values[k]) if r[k] < 0.15 else -1
        best = (det, float(x), float(y), sid, int(m.sum()))
    return best


def fetch_set(name, det, date, xref, yref, nthreads=8):
    f = os.path.join(CUT, f"big_{name}_d{date}.npz")
    if os.path.exists(f): return f
    S = load_set(det, date, names=("psf",)); inf = S["inf"]
    # registered position of reference-frame point (xref, yref) in every exposure (same affine model as the search)
    X = (inf.sx.values + 2044) + inf.axx.values * (xref - 2044) + inf.axy.values * (yref - 2044)
    Y = (inf.sy.values + 2044) + inf.ayx.values * (xref - 2044) + inf.ayy.values * (yref - 2044)
    sizes = load_sizes(); n = len(inf); Sx = 2 * HALF + 1
    data = np.full((n, Sx, Sx), np.nan, "f4"); dq = np.zeros((n, Sx, Sx), "u4"); x0 = np.zeros(n, int); y0 = np.zeros(n, int)
    zp = np.full(n, np.nan); err = [""] * n

    def one(i):
        try:
            c = fetch_cutout(inf.exp.values[i], det, X[i], Y[i], half=HALF, sizes=sizes)
            return i, c["data"], c["dq"], c["x0"], c["y0"], c["njy_per_dn"], ""
        except Exception as e:
            return i, None, None, 0, 0, np.nan, repr(e)
    with ThreadPoolExecutor(nthreads) as p:
        for i, d, q, a, b, z, e in p.map(one, range(n)):
            if d is not None: data[i] = d; dq[i] = q
            x0[i], y0[i], zp[i], err[i] = a, b, z, e
    np.savez_compressed(f, data=data, dq=dq, x0=x0, y0=y0, zp=zp, X=X, Y=Y, mjd=inf.mjd_mid.values, t_h=S["t"],
                        exp=inf.exp.values.astype(str), err=np.array(err), det=det, date=date, xref=xref, yref=yref)
    print(f"{name} date {'AB'[date]} {det}: {n} exposures, {sum(1 for e in err if e)} failed -> {f}", flush=True)
    return f


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--threads", type=int, default=8); a = ap.parse_args()
    os.makedirs(CUT, exist_ok=True)
    rows = []
    for name, T in RULES["targets"].items():
        for date in (1, 0):
            loc = locate(T["ra"], T["dec"], date)
            if loc is None:
                rows.append(dict(name=name, date="AB"[date], covered=False)); print(f"{name}: not on any detector on date {'AB'[date]}", flush=True); continue
            det, x, y, sid, nn = loc
            rows.append(dict(name=name, date="AB"[date], covered=True, det=det, x_ref=x, y_ref=y, sid=sid, n_reg_stars=nn))
            if sid >= 0:           # use the reference star's own reference-frame position
                ref = pd.read_parquet(os.path.join(LCDIR, f"{det}_d{date}_ref.parquet"), columns=["sid", "x_psf", "y_psf"])
                r = ref[ref.sid == sid].iloc[0]; x, y = float(r.x_psf), float(r.y_psf)
            fetch_set(name, det, date, x, y, a.threads)
    pd.DataFrame(rows).to_csv(os.path.join(FU, "coverage_1018.csv"), index=False)
    print(pd.DataFrame(rows).to_string())
