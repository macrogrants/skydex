"""Forced pixel-level photometry of listed sky positions in every exposure of program 1054 that covers them.

 * pixels come from the L2 cal images by HTTP range requests (pix.py), positions from each exposure's gwcs
   (_wcs.asdf) refined by a local shift measured on the centroids of bright comparison stars in the stamp;
   the per-exposure L4 catalogues are NOT used, so a measurement exists whether or not the pipeline detected the star.
 * comparison stars: master-list stars of the catalogue stage within 11 arcsec (their positions and F213 reference
   magnitudes only).
 * fixed apertures r = 0.2, 0.3, 0.4 arcsec; sky = 25th percentile of a 10-16 px annulus.
 * per filter: ensemble zero points (median over comparison stars of magnitude minus star mean, iterated, outlier
   stars dropped); single-measurement error of the target = robust scatter of the zero-point residuals of comparison
   stars within a factor 3 of its flux (>= 8 stars, else all).
Usage: 06_forced.py targets.csv [NTHREADS=6] [filters, default F213,F184,F062,F146,F087]   (targets.csv: id,ra,dec)
Output: work/bulge2/forced/<id>.npz (raw matrices + 41x41 stamps), <id>_exp.csv, <id>_epoch.csv"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json, warnings, numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor
from matplotlib.path import Path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import pix
warnings.simplefilter("ignore")
OUT = os.path.join(WORK, os.environ.get("FORCED_DIR", "forced")); os.makedirs(OUT, exist_ok=True); WCSDIR = os.path.join(TMP, "wcs")
HALF = int(os.environ.get("FORCED_HALF", "110")); PXS = 0.11; KEEP = os.environ.get("FORCED_KEEP", "0") == "1"   # KEEP: also save the whole stamp of every exposure (<id>_full.npz)
RAP = {"02": 0.2 / PXS, "03": 0.3 / PXS, "04": 0.4 / PXS}; SH = 20
TJ = json.load(open(os.path.join(WORK, "tiles.json")))
_U = None


def units():
    global _U
    if _U is None:
        U = pd.read_csv(os.path.join(WORK, "units.csv"))
        if os.path.exists(os.path.join(WORK, "units_e4.csv")):          # single-date filters of 10-12 (pixel stage only)
            U = pd.concat([U, pd.read_csv(os.path.join(WORK, "units_e4.csv"))], ignore_index=True)
        U["P"] = [np.array(p.split(), float).reshape(4, 2) for p in U.poly]
        U["bb"] = [(p[:, 0].min(), p[:, 0].max(), p[:, 1].min(), p[:, 1].max()) for p in U.P]
        _U = U
    return _U


def cover(ra, dec, filters):
    U = units(); out = []
    for u in U.itertuples():
        if u.filt not in filters:
            continue
        b = u.bb
        if b[0] < ra < b[1] and b[2] < dec < b[3] and Path(u.P).contains_point((ra, dec)):
            out.append((u.filt, u.exp, u.det, u.mjd, u.ep))
    out = sorted(set(out), key=lambda r: (r[0], r[3]))
    if os.environ.get("FORCED_FAST", "0") == "1":      # screening mode: F146 limited to the later exposure of each 09-15 visit and 3 of 09-29/30
        e1 = [r for r in out if r[0] == "F146" and r[4] == "E1" and r[1].endswith("_0002")]
        e2 = [r for r in out if r[0] == "F146" and r[4] == "E2"][:3]
        out = [r for r in out if r[0] != "F146"] + e1 + e2
    return out


def comps(ra, dec, rad=11.0):
    """Master stars within rad arcsec (from the 3x3 tiles around the position): ra, dec, ref_F213."""
    ix = int(np.floor((ra - TJ["RA0"]) * C0 / TJ["TS"])); iy = int(np.floor((dec - TJ["DEC0"]) / TJ["TS"])); R = []
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            p = os.path.join(WORK, "tiles", f"{ix+dx}_{iy+dy}.npz")
            if os.path.exists(p):
                z = np.load(p)
                if int(z["n"]) == 0:
                    continue
                m = (np.abs(z["dec"] - dec) < rad / 3600) & (np.abs(z["ra"] - ra) * np.cos(np.radians(dec)) < rad / 3600)
                R.append(np.c_[z["ra"][m], z["dec"][m], z["ref_F213"][m]])
    R = np.vstack(R) if R else np.zeros((0, 3))
    d = np.hypot((R[:, 0] - ra) * np.cos(np.radians(dec)), R[:, 1] - dec) * 3600
    return R[(d < rad) & np.isfinite(R[:, 2])], d[(d < rad) & np.isfinite(R[:, 2])]


def aper(img, x, y, r, sub=5):
    if not (np.isfinite(x) and np.isfinite(y)):
        return np.nan
    x0, x1 = int(np.floor(x - r - 1)), int(np.ceil(x + r + 1)); y0, y1 = int(np.floor(y - r - 1)), int(np.ceil(y + r + 1))
    if x0 < 0 or y0 < 0 or x1 >= img.shape[1] or y1 >= img.shape[0]:
        return np.nan
    yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1]
    o = (np.arange(sub) + 0.5) / sub - 0.5; w = np.zeros(yy.shape)
    for dy in o:
        for dx in o:
            w += ((xx + dx - x) ** 2 + (yy + dy - y) ** 2) <= r * r
    w /= sub * sub
    c = img[y0:y1 + 1, x0:x1 + 1]
    if (~np.isfinite(c) & (w > 0)).any():
        return np.nan
    return float(np.sum(w * c))


def sky(img, x, y, r1=10, r2=16):
    if not (np.isfinite(x) and np.isfinite(y)):
        return np.nan
    x0, x1, y0, y1 = int(x - r2 - 1), int(x + r2 + 2), int(y - r2 - 1), int(y + r2 + 2)
    if x0 < 0 or y0 < 0 or x1 > img.shape[1] or y1 > img.shape[0]:
        return np.nan
    c = img[y0:y1, x0:x1]; yy, xx = np.mgrid[y0:y1, x0:x1]; rr = np.hypot(xx - x, yy - y)
    v = c[(rr >= r1) & (rr <= r2)]
    return np.nanpercentile(v, 25) if np.isfinite(v).sum() > 50 else np.nan


def centroid(img, x, y, h=3):
    if not (np.isfinite(x) and np.isfinite(y)):
        return None
    ix, iy = int(round(x)), int(round(y))
    if ix - h < 0 or iy - h < 0 or ix + h >= img.shape[1] or iy + h >= img.shape[0]:
        return None
    c = img[iy - h:iy + h + 1, ix - h:ix + h + 1].astype(float)
    if not np.isfinite(c).all():
        return None
    c = c - np.percentile(c, 20); c[c < 0] = 0
    if c.sum() <= 0:
        return None
    yy, xx = np.mgrid[-h:h + 1, -h:h + 1]
    return ix + (c * xx).sum() / c.sum() - x, iy + (c * yy).sum() / c.sum() - y


def measure(job):
    """One exposure: fluxes of target (index 0) and comparison stars."""
    filt, exp, det, mjd, ep, ras, decs, ref = job
    key = f"roman/public/1054/L2/{exp}_{det}_{filt.lower()}_cal.asdf"
    n = len(ras); bad = dict(ok=False, filt=filt, exp=exp, det=det, mjd=mjd, ep=ep)
    try:
        w = pix.wcs(key, WCSDIR); px, py = pix.sky2pix(w, ras, decs)
        if not (np.isfinite(px[0]) and 12 < px[0] < 4075 and 12 < py[0] < 4075):
            return bad
        c = pix.cutout(key, px[0], py[0], HALF)
    except Exception as e:
        bad["err"] = repr(e)[:80]; return bad
    img = c["data"].astype(float); dq = c["dq"]; ox, oy = c["org"]
    x = px - ox; y = py - oy
    # local shift from bright comparison stars
    br = np.nonzero((ref < np.nanpercentile(ref[1:], 40) if n > 12 else np.ones(n, bool)) & (np.arange(n) > 0))[0]
    offs = [o for o in (centroid(img, x[i], y[i]) for i in br) if o is not None]
    sh = np.zeros(2); nsh = len(offs)
    if nsh >= 5:
        o = np.array(offs); sh = np.median(o, 0)
        k = np.hypot(*(o - sh).T) < 1.0
        if k.sum() >= 5:
            sh = np.median(o[k], 0)
        if np.hypot(*sh) > 3.0:
            sh = np.zeros(2)
    x = x + sh[0]; y = y + sh[1]
    F = {k: np.full(n, np.nan) for k in RAP}; B = np.full(n, np.nan)
    for i in range(n):
        b = sky(img, x[i], y[i]); B[i] = b
        if not np.isfinite(b):
            continue
        for k, r in RAP.items():
            F[k][i] = aper(img, x[i], y[i], r) - b * np.pi * r * r
    yy, xx = np.indices(img.shape); rr = np.hypot(xx - x[0], yy - y[0]) <= RAP["04"]
    ix, iy = int(round(x[0])), int(round(y[0]))
    st = np.full((2 * SH + 1, 2 * SH + 1), np.nan, np.float32)
    if SH <= ix < img.shape[1] - SH and SH <= iy < img.shape[0] - SH:
        st = img[iy - SH:iy + SH + 1, ix - SH:ix + SH + 1].astype(np.float32)
    out = dict(ok=True, filt=filt, exp=exp, det=det, mjd=mjd, ep=ep, F=F, B=B, x=float(px[0] + sh[0]), y=float(py[0] + sh[1]), shx=float(sh[0]), shy=float(sh[1]), nsh=nsh,
               ndq=int((dq[rr] != 0).sum()), dqor=int(np.bitwise_or.reduce(dq[rr])) if rr.any() else 0, stamp=st, fx=float(x[0] - ix), fy=float(y[0] - iy))
    if KEEP:        # whole stamp, dq, star positions in stamp pixels, sky background, local pixel -> (east, north) arcsec matrix
        r0, d0 = w(px[0], py[0]); r1, d1 = w(px[0] + 1, py[0]); r2, d2 = w(px[0], py[0] + 1); cd = np.cos(np.radians(d0))
        out["full"] = dict(img=img.astype(np.float32), dq=dq.astype(np.uint32), xs=x.astype(np.float32), ys=y.astype(np.float32), sky=B.astype(np.float32),
                           jac=np.array([[(r1 - r0) * cd * 3600, (r2 - r0) * cd * 3600], [(d1 - d0) * 3600, (d2 - d0) * 3600]], float))
    return out


def reduce_target(tid, M, ref, dist):
    """Ensemble differential photometry per filter.  M: list of measure() dicts (ok only)."""
    rows = []
    for filt in sorted(set(m["filt"] for m in M)):
        E = [m for m in M if m["filt"] == filt]
        frows = [dict(id=tid, filt=filt, exp=m["exp"], det=m["det"], mjd=m["mjd"], ep=m["ep"], x=m["x"], y=m["y"], shx=m["shx"], shy=m["shy"], nsh=m["nsh"], ndq=m["ndq"], dqor=m["dqor"]) for m in E]
        for apk in RAP:
            Fm = np.array([m["F"][apk] for m in E])                       # exposures x stars
            with np.errstate(all="ignore"):
                mag = np.where(Fm > 0, -2.5 * np.log10(Fm), np.nan)
            nE, nS = mag.shape
            good_e = np.array([m["ep"] != "E1" for m in E]);  good_e = good_e if good_e.any() else np.ones(nE, bool)
            cmp_ = np.ones(nS, bool); cmp_[0] = False; cmp_ &= (dist > 0.6)
            cmp_ &= np.isfinite(mag).sum(0) >= max(1, int(0.7 * nE))
            zp = np.zeros(nE)
            for it in range(4):
                mu = np.nanmedian(np.where(good_e[:, None], mag - zp[:, None], np.nan), 0)
                mu = np.where(np.isfinite(mu), mu, np.nanmedian(mag - zp[:, None], 0))
                res = mag - mu[None, :]
                zp = np.array([np.nanmedian(res[j, cmp_]) if np.isfinite(res[j, cmp_]).sum() >= 3 else np.nan for j in range(nE)])
                if it == 1 and cmp_.sum() > 12:
                    rr = res - zp[:, None]; sc = 1.4826 * np.nanmedian(np.abs(rr), 0)
                    cmp_ &= ~(sc > 3 * np.nanmedian(sc[cmp_]))
            rr = res - zp[:, None]                                         # residuals of every star
            fn = Fm * 10 ** (0.4 * zp[:, None])                            # fluxes on the common scale
            ft = np.nanmedian(np.where(good_e, fn[:, 0], np.nan)); ft = ft if np.isfinite(ft) and ft > 0 else np.nanmedian(np.abs(fn[:, 0]))
            mf = np.nanmedian(np.where(good_e[:, None], fn, np.nan), 0)
            sim = cmp_ & (mf > ft / 3) & (mf < ft * 3)
            if sim.sum() < 8:
                sim = cmp_.copy()
            # absolute scale: F213 reference magnitudes of the comparison stars (other filters: instrumental)
            with np.errstate(all="ignore"):
                zabs = np.nanmedian(ref[cmp_] + 2.5 * np.log10(mf[cmp_])) if filt == "F213" else np.nan
            # error model: scatter of similar-flux comparison stars about their own mean over the good exposures
            # (mean, not median, so that no exposure is its own baseline), inflated by sqrt(n/(n-1)); floor 0.3%
            ng = max(int(good_e.sum()), 2)
            mb = np.nanmean(np.where(good_e[:, None], fn, np.nan), 0)
            for j, m in enumerate(E):
                frac = (fn[j, sim] - mb[sim]) / mb[sim]
                e_rel = 1.4826 * np.nanmedian(np.abs(frac - np.nanmedian(frac))) * (np.sqrt(ng / (ng - 1.0)) if good_e[j] else 1.0) if np.isfinite(frac).sum() >= 4 else np.nan
                e_rel = max(e_rel, 0.003) if np.isfinite(e_rel) else np.nan
                r = frows[j]
                if apk == "04":
                    r.update(ncomp=int(cmp_.sum()), nsim=int(sim.sum()), zp=zp[j], zabs=zabs,
                             zp_err=1.4826 * np.nanmedian(np.abs(rr[j, cmp_])) / np.sqrt(max(1, np.isfinite(rr[j, cmp_]).sum())))
                r["f" + apk] = fn[j, 0]; r["e" + apk] = e_rel * ft if np.isfinite(e_rel) else np.nan; r["fbase" + apk] = ft
        rows += frows
    X = pd.DataFrame(rows)
    if not len(X):
        return X, pd.DataFrame()
    # per filter and epoch
    er = []
    for (filt, ep), g in X.groupby(["filt", "ep"]):
        d = dict(id=tid, filt=filt, ep=ep, mjd=g.mjd.mean(), n=len(g))
        for apk in RAP:
            f = g["f" + apk].values; e = g["e" + apk].values; k = np.isfinite(f) & np.isfinite(e) & (e > 0)
            if k.sum() == 0:
                d["f" + apk] = np.nan; d["e" + apk] = np.nan; continue
            w = 1 / e[k] ** 2; fm = np.sum(w * f[k]) / w.sum() if k.sum() < 3 else np.median(f[k])
            em = 1 / np.sqrt(w.sum()) * (1.2533 if k.sum() >= 3 else 1.0)
            if k.sum() >= 3:
                em = max(em, 1.4826 * np.median(np.abs(f[k] - fm)) / np.sqrt(k.sum()))
            d["f" + apk] = fm; d["e" + apk] = em; d["fbase" + apk] = g["fbase" + apk].iloc[0]
        er.append(d)
    return X, pd.DataFrame(er)


def run_target(tid, ra, dec, filters, pool):
    op = os.path.join(OUT, f"{tid}_exp.csv")
    if os.path.exists(op):
        return pd.read_csv(op), pd.read_csv(os.path.join(OUT, f"{tid}_epoch.csv"))
    R, d = comps(ra, dec)
    ras = np.r_[ra, R[:, 0]]; decs = np.r_[dec, R[:, 1]]; ref = np.r_[np.nan, R[:, 2]]; dist = np.r_[0.0, d]
    # the target itself may be a master star: drop it from the comparison list
    keep = np.r_[True, d > 0.15]; ras, decs, ref, dist = ras[keep], decs[keep], ref[keep], dist[keep]
    jobs = [(f, e, dt, mjd, ep, ras, decs, ref) for (f, e, dt, mjd, ep) in cover(ra, dec, filters)]
    M = [m for m in pool.map(measure, jobs)]
    nfail = sum(1 for m in M if not m["ok"] and "err" in m)
    M = [m for m in M if m["ok"]]
    if not M:
        return pd.DataFrame(), pd.DataFrame()
    X, Ep = reduce_target(tid, M, ref, dist)
    X["nfail"] = nfail
    np.savez_compressed(os.path.join(OUT, f"{tid}.npz"), ras=ras, decs=decs, ref=ref, dist=dist, filt=[m["filt"] for m in M], exp=[m["exp"] for m in M], det=[m["det"] for m in M],
                        mjd=[m["mjd"] for m in M], ep=[m["ep"] for m in M], F04=np.array([m["F"]["04"] for m in M]), F02=np.array([m["F"]["02"] for m in M]),
                        F03=np.array([m["F"]["03"] for m in M]), stamps=np.array([m["stamp"] for m in M]), frac=np.array([[m["fx"], m["fy"]] for m in M]))
    if KEEP:
        np.savez_compressed(os.path.join(OUT, f"{tid}_full.npz"), **{k: np.array([m["full"][k] for m in M]) for k in ("img", "dq", "xs", "ys", "sky", "jac")})
    Ep.to_csv(os.path.join(OUT, f"{tid}_epoch.csv"), index=False); X.to_csv(op, index=False)
    return X, Ep


if __name__ == "__main__":
    T = pd.read_csv(sys.argv[1]); nth = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    filters = (sys.argv[3] if len(sys.argv) > 3 else "F213,F184,F062,F146,F087").split(",")
    with ThreadPoolExecutor(nth) as pool:
        for k, t in enumerate(T.itertuples()):
            try:
                X, Ep = run_target(str(t.id), t.ra, t.dec, filters, pool)
                print(k, t.id, "exposures", len(X), "epochs", len(Ep), flush=True)
            except Exception as e:
                print(k, t.id, "FAILED", repr(e)[:200], flush=True)
