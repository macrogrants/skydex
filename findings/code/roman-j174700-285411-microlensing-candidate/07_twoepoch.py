"""Two-epoch comparison: 2026-09-15 (night 1) versus 2026-09-29/30 (night 2), F146.
Each usable night-1 exposure is calibrated directly against the night-2 reference flux (median of
the night-2 exposures) of the same stars: sky match per night-1 detector, then a smooth common-mode
model in night-1 detector position and a free function of magnitude, fitted separately for every
(night-1 detector, night-2 detector) pair.  dm > 0 means BRIGHTER on night 2.
A control uses the same machinery on two disjoint halves of the night-1 exposures (no real 14-day
signal can be present there) and on two halves of night 2.
Output: work/bulge/twoepoch/field<f>.parquet, twoepoch_noise.csv
Usage: 07_twoepoch.py [NPROC=6]"""
import os, sys, glob, warnings, numpy as np, pandas as pd
from multiprocessing import Pool
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import lcproc as L
warnings.simplefilter("ignore")
C = L.CUTS
OUT = os.path.join(WORK, "twoepoch")
KEYS = ["aper04_flux", "aper08_flux", "aper02_flux"]
ROUND1 = 0.2      # night-1 exposures: aligned and |median roundness1| below this


def good_n1(z):
    return np.isfinite(z["align_rms"]) & (np.abs(z["roundness"]) < ROUND1)


def poly(x, y):
    u = x / 2044.0 - 1; v = y / 2044.0 - 1
    return np.stack([np.ones_like(u), u, v, u * u, u * v, v * v, u ** 3, u * u * v, u * v * v, v ** 3], 1)


def calibrate(dm, x, y, mag, grp):
    """Remove position polynomial + free magnitude function, separately per group (night-2 detector)."""
    out = np.full(len(dm), np.nan)
    for gname in np.unique(grp):
        s = (grp == gname) & np.isfinite(dm) & np.isfinite(mag)
        if s.sum() < 300:
            continue
        r = dm.copy()
        D = poly(x, y)
        mb = np.clip(((mag - 14.0) / 0.1).astype(int), 0, 79)
        corr = np.zeros(len(dm))
        for it in range(3):
            rr = r - corr
            k = s & (np.abs(rr - np.nanmedian(rr[s])) < 4 * 1.4826 * np.nanmedian(np.abs(rr[s] - np.nanmedian(rr[s]))))
            # magnitude function: median in 0.1 mag bins (>=30 stars), interpolated
            cen = []; val = []
            for b in np.unique(mb[k]):
                q = k & (mb == b)
                if q.sum() >= 30:
                    cen.append(14.05 + 0.1 * b); val.append(np.median(rr[q]))
            if len(cen) < 2:
                break
            fm = np.interp(mag, cen, val)
            c, *_ = np.linalg.lstsq(D[k], (r - fm)[k], rcond=None)
            corr = fm + D @ c
        out[s] = (r - corr)[s]
    return out


def night2_table(f):
    rows = []
    for det in DETS:
        p = os.path.join(LC, f"f{f}_n2_{det}.npz")
        if not os.path.exists(p):
            continue
        z = np.load(p); g = L.good_exposures(z)
        d = dict(det2=np.full(len(z["x"]), det), i2=np.arange(len(z["x"])), x2=z["x"], y2=z["y"], ra=z["ra"], dec=z["dec"],
                 nfrac2=np.isfinite(z["aper04_flux"][:, g]).mean(1), nn=z["nn_distance"])
        for k in KEYS:
            F = z[k][:, g].astype(np.float64); F[F <= 0] = np.nan
            d["m2_" + k[:6]] = abmag(np.nanmedian(F, 1))
        F = z["aper04_flux"][:, g].astype(np.float64); F[F <= 0] = np.nan
        m = abmag(F)
        d["rms2"] = 1.4826 * np.nanmedian(np.abs(m - np.nanmedian(m, 1)[:, None]), 1)
        with np.errstate(all="ignore"):
            d["R2"] = np.nanmedian(np.log(z["psf_flux"][:, g].astype(np.float64) / F), 1)   # ln(psf/aper04): masked-core diagnostic
        # night-2 internal split control: first half of the good exposures minus second half
        h = g.sum() // 2
        d["m2a"] = abmag(np.nanmedian(F[:, :h], 1)); d["m2b"] = abmag(np.nanmedian(F[:, h:], 1))
        rows.append(pd.DataFrame(d))
    return pd.concat(rows, ignore_index=True)


def field(f):
    out = os.path.join(OUT, f"field{f}.parquet")
    T2 = night2_table(f)
    c0 = np.cos(np.radians(np.nanmedian(T2.dec)))
    ok2 = np.isfinite(T2.ra.values) & np.isfinite(T2.dec.values)
    T2 = T2[ok2].reset_index(drop=True)
    tree = cKDTree(np.c_[T2.ra.values * c0, T2.dec.values])
    res = []; info = []
    for det in DETS:
        p = os.path.join(LC, f"f{f}_n1_{det}.npz")
        if not os.path.exists(p):
            continue
        z = np.load(p); g = good_n1(z); ng = int(g.sum())
        if ng < 2:
            info.append((f, det, ng, 0)); continue
        ra = z["ra"]; dec = z["dec"]
        P = np.c_[ra * c0, dec]
        okp = np.isfinite(P).all(1)
        # WCS offset between the two dates, as a linear function of night-1 pixel position
        off = np.zeros((len(P), 2))
        for r in (0.4, 0.2, 0.12):
            d, j = tree.query(np.where(okp[:, None], P + off, 0.0), distance_upper_bound=r / 3600)
            m = np.isfinite(d) & okp
            if m.sum() < 200:
                break
            A = np.c_[np.ones(m.sum()), z["x"][m] / 2044 - 1, z["y"][m] / 2044 - 1]
            cc, *_ = np.linalg.lstsq(A, T2[["ra", "dec"]].values[j[m]] * [c0, 1] - P[m], rcond=None)
            off = np.c_[np.ones(len(P)), z["x"] / 2044 - 1, z["y"] / 2044 - 1] @ cc
        d, j = tree.query(np.where(okp[:, None], P + off, 0.0), distance_upper_bound=0.12 / 3600)
        m = np.isfinite(d) & okp
        # uniqueness
        jj = j[m]; i1 = np.nonzero(m)[0]
        o = np.argsort(d[m]); _, first = np.unique(jj[o], return_index=True)
        i1 = i1[o][first]; jj = jj[o][first]
        t = T2.iloc[jj].reset_index(drop=True).copy()
        t["det1"] = det; t["i1"] = i1; t["x1"] = z["x"][i1]; t["y1"] = z["y"][i1]; t["sep"] = d[i1] * 3600; t["n1exp"] = ng
        gi = np.nonzero(g)[0]
        with np.errstate(all="ignore"):
            F4 = z["aper04_flux"][i1][:, gi].astype(np.float64); F4[F4 <= 0] = np.nan
            t["R1"] = np.nanmedian(np.log(z["psf_flux"][i1][:, gi].astype(np.float64) / F4), 1)
        for k in KEYS:
            kk = k[:6]
            dms = []
            for e in gi:
                F1 = z[k][i1, e].astype(np.float64); F1[F1 <= 0] = np.nan
                dm = abmag(F1) - t["m2_" + kk].values        # m1 - m2 : positive = brighter on night 2
                dms.append(calibrate(dm, t.x1.values, t.y1.values, t["m2_" + kk].values, t.det2.values))
            dms = np.array(dms)
            t["dm_" + kk] = np.nanmedian(dms, 0)
            t["dmmin_" + kk] = np.nanmin(np.where(np.isfinite(dms), dms, np.inf), 0)
            t["dmmax_" + kk] = np.nanmax(np.where(np.isfinite(dms), dms, -np.inf), 0)
            t["nok_" + kk] = np.isfinite(dms).sum(0)
            if k == "aper04_flux":
                # night-1 internal control: first half of usable exposures vs second half
                h = len(gi) // 2
                t["ctl1"] = np.nanmedian(dms[:h], 0) - np.nanmedian(dms[h:], 0)
                t["ctl1_na"] = np.isfinite(dms[:h]).sum(0); t["ctl1_nb"] = np.isfinite(dms[h:]).sum(0)
        t["ctl2"] = calibrate((t.m2a - t.m2b).values, t.x2.values, t.y2.values, t.m2_aper04.values, t.det2.values)
        res.append(t); info.append((f, det, ng, len(t)))
    R = pd.concat(res, ignore_index=True)
    R["field"] = f
    os.makedirs(OUT, exist_ok=True)
    R.to_parquet(out, index=False)
    return f, info, len(R)


if __name__ == "__main__":
    nproc = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    with Pool(nproc) as p:
        allinfo = []
        for f, info, n in p.imap_unordered(field, range(6)):
            print("field", f, "matched rows", n, flush=True); allinfo += info
    I = pd.DataFrame(allinfo, columns=["field", "det1", "n1_good_exp", "n_matched"])
    I.to_csv(os.path.join(OUT, "units_n1.csv"), index=False)
    print(I.groupby("field").agg(dets=("det1", "size"), dets_used=("n_matched", lambda s: (s > 0).sum()), n1exp_med=("n1_good_exp", "median"), n=("n_matched", "sum")))
