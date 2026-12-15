#!/usr/bin/env python3
"""TIC 299941037: ephemeris, eclipse depths and folded light curve from TESS SPOC 2-min data.

Usage: python3 analyze.py [cache_dir]
Downloads the 12 SPOC light curves from MAST into cache_dir (default ./tess_cache) if missing,
then writes results.json next to this script. Needs numpy and astropy.
"""
import json, os, sys, urllib.request
import numpy as np
from astropy.io import fits

TIC = 299941037
PRODUCTS = [
    "tess2020186164531-s0027-0000000299941037-0189-s", "tess2020212050318-s0028-0000000299941037-0190-s",
    "tess2020238165205-s0029-0000000299941037-0193-s", "tess2020294194027-s0031-0000000299941037-0198-s",
    "tess2020324010417-s0032-0000000299941037-0200-s", "tess2021014023720-s0034-0000000299941037-0204-s",
    "tess2021039152502-s0035-0000000299941037-0205-s", "tess2021065132309-s0036-0000000299941037-0207-s",
    "tess2021091135823-s0037-0000000299941037-0208-s", "tess2021118034608-s0038-0000000299941037-0209-s",
    "tess2021146024351-s0039-0000000299941037-0210-s", "tess2025258001959-s0097-0000000299941037-0294-s",
]
MAST = "https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:TESS/product/{}_lc.fits"
P_START, T0_START = 2.6366674, 2334.96699  # BTJD, from a BLS search; refined below
WIN = 0.05      # half-window around each eclipse, days
OOT = (0.045, 0.12)  # local baseline ring, days from mid-eclipse


def load(cache):
    os.makedirs(cache, exist_ok=True)
    T, F, S = [], [], []
    for p in PRODUCTS:
        path = os.path.join(cache, p + "_lc.fits")
        if not os.path.exists(path) or os.path.getsize(path) == 0:
            urllib.request.urlretrieve(MAST.format(p), path)
        with fits.open(path) as h:
            d, sec = h[1].data, h[0].header["SECTOR"]
            m = (d["QUALITY"] == 0) & np.isfinite(d["PDCSAP_FLUX"]) & np.isfinite(d["TIME"])
            f = d["PDCSAP_FLUX"][m]
            T.append(d["TIME"][m]); F.append(f / np.median(f)); S.append(np.full(m.sum(), sec))
    return np.concatenate(T), np.concatenate(F), np.concatenate(S)


def eclipse_times(T, F, P, t0, off):
    """Locally normalise each eclipse, build a median template, fit each eclipse's shift on a grid."""
    n = np.round((T - t0) / P - off)
    dt = T - (t0 + (n + off) * P)
    Fn = np.full_like(F, np.nan)
    for ep in np.unique(n):
        m = n == ep
        o = m & (np.abs(dt) > OOT[0]) & (np.abs(dt) < OOT[1])
        if o.sum() > 20:
            Fn[m] = F[m] / np.median(F[o])
    edges = np.linspace(-WIN, WIN, 101); bc = (edges[1:] + edges[:-1]) / 2
    i = np.digitize(dt, edges) - 1
    tpl = np.array([np.nanmedian(Fn[i == k]) for k in range(100)])
    out, shifts = [], np.linspace(-0.01, 0.01, 401)
    for ep in np.unique(n):
        m = (n == ep) & (np.abs(dt) < WIN) & np.isfinite(Fn)
        if m.sum() < 40:
            continue
        chi = [np.sum((Fn[m] - np.interp(dt[m] - s, bc, tpl)) ** 2) for s in shifts]
        k = int(np.argmin(chi))
        if 0 < k < len(shifts) - 1:
            out.append((ep + off, t0 + (ep + off) * P + shifts[k], 1 - Fn[m].min()))
    return np.array(out), bc, tpl


def depth(F, ph, centre):
    ine = np.abs(ph - centre) < 0.003
    base = (np.abs(ph - centre) > 0.02) & (np.abs(ph - centre) < 0.045)
    d = 1 - np.median(F[ine]) / np.median(F[base])
    e = np.hypot(1.2533 * np.std(F[ine]) / np.sqrt(ine.sum()), 1.2533 * np.std(F[base]) / np.sqrt(base.sum()))
    return d, e


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    T, F, S = load(sys.argv[1] if len(sys.argv) > 1 else "tess_cache")
    prim, bc, tpl_p = eclipse_times(T, F, P_START, T0_START, 0.0)
    A = np.vstack([np.ones(len(prim)), prim[:, 0]]).T
    sol = np.linalg.lstsq(A, prim[:, 1], rcond=None)[0]
    res = prim[:, 1] - A @ sol
    cov = np.linalg.inv(A.T @ A) * np.var(res, ddof=2)
    T0, P = sol
    sec, _, tpl_s = eclipse_times(T, F, P, T0, 0.5)
    sec_off = sec[:, 1] - (T0 + P * sec[:, 0])
    ph = ((T - T0) / P + 0.25) % 1 - 0.25
    dp, ep_ = depth(F, ph, 0.0); ds, es = depth(F, ph, 0.5)
    w = bc[tpl_p < 0.995]
    # per-sector depths
    per_sector = {}
    for s in np.unique(S):
        m = S == s
        per_sector[int(s)] = {"primary": round(float(depth(F[m], ph[m], 0)[0]), 4), "secondary": round(float(depth(F[m], ph[m], 0.5)[0]), 4)}
    # binned fold for the viewer (phase -0.25..0.75, 0.004 phase bins), plus zooms
    edges = np.arange(-0.25, 0.7501, 0.004); i = np.digitize(ph, edges) - 1
    fold = [[round((edges[k] + edges[k + 1]) / 2, 4), round(float(np.median(F[i == k])), 5)]
            for k in range(len(edges) - 1) if (i == k).sum() > 10]
    r = {
        "tic": TIC, "sectors": sorted(int(s) for s in np.unique(S)), "n_points": int(len(T)),
        "T0_btjd": round(T0, 6), "T0_bjd": round(T0 + 2457000, 6), "T0_err_d": float(f"{np.sqrt(cov[0,0]):.2g}"),
        "period_d": round(P, 8), "period_err_d": float(f"{np.sqrt(cov[1,1]):.2g}"),
        "n_primary_timed": len(prim), "primary_oc_rms_min": round(float(np.std(res) * 1440), 2),
        "n_secondary_timed": len(sec),
        "secondary_offset_from_half_min": round(float(np.mean(sec_off) * 1440), 2),
        "secondary_offset_err_min": round(float(np.std(sec_off) * 1440 / np.sqrt(len(sec_off))), 2),
        "primary_depth": round(float(dp), 4), "primary_depth_err": round(float(ep_), 4),
        "secondary_depth": round(float(ds), 4), "secondary_depth_err": round(float(es), 4),
        "primary_template_depth": round(float(1 - tpl_p.min()), 4), "secondary_template_depth": round(float(1 - tpl_s.min()), 4),
        "primary_duration_h": round(float((w.max() - w.min()) * 24), 2),
        "per_sector_depths": per_sector, "fold_binned": fold,
    }
    with open(os.path.join(here, "results.json"), "w") as fh:
        json.dump(r, fh, indent=1, default=float)
    print(json.dumps({k: v for k, v in r.items() if k != "fold_binned"}, indent=1, default=float))


if __name__ == "__main__":
    main()
