"""Forced pixel-level differential photometry of one sky position in every exposure that covers it (any filter).
The per-exposure catalogue is used ONLY for astrometry (matching to a master list of sky positions and fitting a local
affine sky->pixel transform); all fluxes are measured here on the cal-image pixels with fixed r = 0.4" apertures
(also 0.2" and 0.8") at the predicted positions, so a measurement exists whether or not the pipeline detected the star.

 step 1  download each cal image (3 at a time), keep a 301x301 px stamp (data, dq, err) and the catalogue rows within
         450 px, delete the image                                   -> work/bulge/s00200/stamps_<id>.npz
 step 2  master list = catalogue of the reference exposure (F213 09-30 if present, else F146 09-29/30, else the first);
         per exposure: affine fit master (xi, eta) -> (x, y), aperture sums, sky = 20th percentile in a 12-18 px annulus
 step 3  per filter: zero point of each exposure relative to that filter's reference exposure = median over comparison
         stars (master stars with valid pixels in every exposure of the filter, 0.3-30 x the target flux, residual rms
         not an outlier); single-measurement error = robust scatter of the comparison stars within a factor 2.5 of the
         target flux in that exposure (>= 8 stars, else all), plus the zero-point error.
Usage: 24_forced_phot.py <id> <ra> <dec> <coverage.csv> [filters|all] [max exposures per filter and date|0]
Output: work/bulge/s00200/forced_<id>.csv (one row per exposure), forced_<id>.npz (comparison-star matrices)"""
import os, sys, warnings, numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import s3util
warnings.simplefilter("ignore")
OUT = os.path.join(WORK, "s00200"); IMG = os.path.join(TMP, "img"); os.makedirs(IMG, exist_ok=True)
HALF = 150; PXS = 0.11; RAP = {"02": 0.2 / PXS, "04": 0.4 / PXS, "08": 0.8 / PXS}


def stamp(r):
    """Download one cal image and return the stamp around (r.x, r.y) plus nearby catalogue rows."""
    import asdf
    stem = f"{r.exp}_{r.det}_{r.filt.lower()}"
    p = os.path.join(IMG, stem + "_cal.asdf")
    s3util.get(f"roman/public/{int(r.program)}/L2/{stem}_cal.asdf", p)
    ix, iy = int(round(r.x)), int(round(r.y))
    out = {}
    with asdf.open(p) as af:
        ro = af["roman"]
        for k in ("data", "dq", "err"):
            a = np.asarray(ro[k]); s = np.zeros((2 * HALF + 1, 2 * HALF + 1), np.uint32 if k == "dq" else np.float32)
            if k != "dq":
                s[:] = np.nan
            y0, y1, x0, x1 = max(iy - HALF, 0), min(iy + HALF + 1, a.shape[0]), max(ix - HALF, 0), min(ix + HALF + 1, a.shape[1])
            s[y0 - (iy - HALF):y1 - (iy - HALF), x0 - (ix - HALF):x1 - (ix - HALF)] = a[y0:y1, x0:x1]
            out[k] = s
    os.remove(p)
    z = np.load(os.path.join(CAT, r.filt.lower(), stem + ".npz"))
    m = (np.abs(z["x_psf"] - r.x) < 450) & (np.abs(z["y_psf"] - r.y) < 450)
    out["cat"] = np.c_[z["x_psf"][m] - (ix - HALF), z["y_psf"][m] - (iy - HALF), z["ra_psf"][m], z["dec_psf"][m], z["aper04_flux"][m], z["psf_flags"][m], z["image_flags"][m]]
    out["org"] = (ix, iy)
    return out


def aper(img, x, y, r, sub=5):
    x0, x1 = int(np.floor(x - r - 1)), int(np.ceil(x + r + 1)); y0, y1 = int(np.floor(y - r - 1)), int(np.ceil(y + r + 1))
    if x0 < 0 or y0 < 0 or x1 >= img.shape[1] or y1 >= img.shape[0]:
        return np.nan, 0
    yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1]
    o = (np.arange(sub) + 0.5) / sub - 0.5
    w = np.zeros(yy.shape)
    for dy in o:
        for dx in o:
            w += ((xx + dx - x) ** 2 + (yy + dy - y) ** 2) <= r * r
    w /= sub * sub
    c = img[y0:y1 + 1, x0:x1 + 1]
    return float(np.nansum(w * c)), int((~np.isfinite(c) & (w > 0)).sum())


def sky(img, x, y, r1=12, r2=18):
    x0, x1, y0, y1 = int(x - r2 - 1), int(x + r2 + 2), int(y - r2 - 1), int(y + r2 + 2)
    if x0 < 0 or y0 < 0 or x1 > img.shape[1] or y1 > img.shape[0]:
        return np.nan
    c = img[y0:y1, x0:x1]; yy, xx = np.mgrid[y0:y1, x0:x1]; rr = np.hypot(xx - x, yy - y)
    v = c[(rr >= r1) & (rr <= r2)]
    return np.nanpercentile(v, 20) if np.isfinite(v).sum() > 50 else np.nan


def run(tid, ra0, dec0, cov, filters="all", maxper=0, verbose=True):
    C = pd.read_csv(cov); C = C[C.inside].copy()
    if "program" not in C:
        C["program"] = 1054
    if filters != "all":
        C = C[C.filt.isin(filters.split(","))]
    C["day"] = np.floor(C.mjd + 0.3).astype(int)
    if maxper:
        C = C.sort_values("mjd").groupby(["filt", "day"]).head(maxper)
    C = C.sort_values(["filt", "mjd", "det"]).reset_index(drop=True)
    sp = os.path.join(OUT, f"stamps_{tid}.npz")
    if os.path.exists(sp):
        Z = np.load(sp, allow_pickle=True); S = list(Z["S"])
        assert len(S) == len(C), "stamp file does not match the coverage list; delete it to re-download"
    else:
        with ThreadPoolExecutor(3) as ex:
            S = list(ex.map(stamp, [r for r in C.itertuples()]))
        np.savez_compressed(sp, S=np.array(S, dtype=object))
    c0 = np.cos(np.radians(dec0))
    tp = lambda ra, dec: ((np.asarray(ra) - ra0) * c0 * 3600, (np.asarray(dec) - dec0) * 3600)
    # ---- master list
    def refrank(i):
        r = C.iloc[i]
        return (0 if (r.filt == "F213" and 61312 < r.mjd < 61314) else 1 if (r.filt == "F146" and 61312 < r.mjd < 61314) else 2, i)
    iref = min(range(len(C)), key=refrank)
    for s_ in S:                                                     # catalogue rows without a PSF position are not usable for astrometry
        s_["cat"] = s_["cat"][np.isfinite(s_["cat"][:, :4]).all(1)]
    cat = S[iref]["cat"]; xi, eta = tp(cat[:, 2], cat[:, 3])
    keep = (np.hypot(xi, eta) < 45) & (cat[:, 4] > 0)
    M = np.c_[xi[keep], eta[keep]]; Mflux = cat[keep, 4]
    d0 = np.hypot(M[:, 0], M[:, 1])
    if d0.min() < 0.08:
        it = int(d0.argmin()); tgt_in_master = True
    else:
        M = np.vstack([M, [0.0, 0.0]]); Mflux = np.r_[Mflux, np.nan]; it = len(M) - 1; tgt_in_master = False
    if verbose:
        print(f"{tid}: {len(C)} exposures; master list from {C.filt[iref]} {C.exp[iref]} {C.det[iref]} ({len(M)} sources within 45\"); target in master list: {tgt_in_master} (offset {d0.min():.3f}\")")
    inner = np.nonzero(np.hypot(M[:, 0], M[:, 1]) < 13.5)[0]          # stars whose apertures and sky annuli stay inside every stamp
    if it not in inner:
        inner = np.r_[inner, it]
    tree = cKDTree(M)
    nE, nS = len(C), len(inner)
    F = {k: np.full((nE, nS), np.nan) for k in RAP}; NB = np.zeros((nE, nS), int); XY = np.full((nE, nS, 2), np.nan)
    arms = np.full(nE, np.nan); an = np.zeros(nE, int); ferr = np.full(nE, np.nan); ndq = np.zeros(nE, int)
    for n in range(nE):
        cat = S[n]["cat"]; xi, eta = tp(cat[:, 2], cat[:, 3])
        ok = np.ones(len(cat), bool); off = np.zeros(2)
        for it_ in range(3):                                          # match with the median offset removed
            d, j = tree.query(np.c_[xi, eta] - off, distance_upper_bound=0.25 if it_ == 0 else 0.12)
            m = np.isfinite(d)
            if m.sum() < 6:
                break
            off = np.median(np.c_[xi, eta][m] - M[j[m]], 0)
        if m.sum() < 6:
            continue
        A = np.c_[np.ones(m.sum()), M[j[m]]]; X = cat[m, 0]; Y = cat[m, 1]; w = np.ones(m.sum(), bool)
        for it_ in range(4):
            cx = np.linalg.lstsq(A[w], X[w], rcond=None)[0]; cy = np.linalg.lstsq(A[w], Y[w], rcond=None)[0]
            res = np.hypot(A @ cx - X, A @ cy - Y); s_ = 1.4826 * np.median(res[w]); w = res < max(3 * s_, 0.05)
        arms[n] = np.sqrt(np.mean(res[w] ** 2)); an[n] = int(w.sum())
        Ai = np.c_[np.ones(nS), M[inner]]; px = Ai @ cx; py = Ai @ cy; XY[n] = np.c_[px, py]
        img = S[n]["data"].astype(float)
        for k in range(nS):
            b = sky(img, px[k], py[k])
            for key, r in RAP.items():
                f, nb = aper(img, px[k], py[k], r)
                F[key][n, k] = f - b * np.pi * r * r if nb == 0 else np.nan
        kt = int(np.nonzero(inner == it)[0][0])
        yy, xx = np.indices(img.shape); rr = np.hypot(xx - px[kt], yy - py[kt]) <= RAP["04"]
        ferr[n] = np.sqrt(np.nansum(S[n]["err"][rr].astype(float) ** 2)); ndq[n] = int((S[n]["dq"][rr] != 0).sum())
    kt = int(np.nonzero(inner == it)[0][0])
    rows = []; keepz = {}
    for filt in C.filt.unique():
        E = np.nonzero((C.filt == filt).values & np.isfinite(arms))[0]
        if len(E) == 0:
            continue
        # reference exposure: the first 09-29/30 exposure, else the first exposure that is not trailed
        # (a trailed frame has far fewer astrometric matches)
        refs = [e for e in E if 61312 < C.mjd[e] < 61314] or [e for e in E if an[e] >= 0.5 * max(an[E])]
        e0 = refs[0]
        f = F["04"][E]; fr = F["04"][e0]
        tf = fr[kt]
        valid = np.isfinite(f).all(0) & (f > 0).all(0) & (np.arange(nS) != kt) & (np.hypot(*(M[inner] - M[it]).T) > 6 * PXS)
        if np.isfinite(tf) and tf > 0:
            snr_ref = tf / ferr[e0]
        else:
            snr_ref = 0
        if snr_ref > 10:
            comp = valid & (fr > 0.3 * tf) & (fr < 30 * tf)
        else:                                                          # target not measurable in this filter: use the brightest stars
            comp = valid & (fr >= np.sort(fr[valid])[-min(60, valid.sum())]) if valid.sum() else valid
        for it_ in range(2):
            dm = -2.5 * np.log10(f[:, comp] / fr[comp][None, :])
            zp = np.median(dm, 1); res = dm - zp[:, None]
            if len(E) >= 3 and it_ == 0:
                rms = 1.4826 * np.median(np.abs(res - np.median(res, 0)), 0) + np.abs(np.median(res, 0))
                bad = rms > 3 * np.median(rms)
                ci = np.nonzero(comp)[0]; comp[ci[bad]] = False
        ci = np.nonzero(comp)[0]
        sim = (fr[ci] > tf / 2.5) & (fr[ci] < tf * 2.5) if snr_ref > 10 else np.ones(len(ci), bool)
        if sim.sum() < 8:
            sim = np.ones(len(ci), bool)
        keepz[filt] = dict(E=E, comp=inner[ci], res=res, zp=zp, fref=fr[ci], sim=sim)
        for q, e in enumerate(E):
            sc = 1.4826 * np.median(np.abs(res[q, sim] - np.median(res[q, sim]))) if e != e0 else np.nan
            scall = 1.4826 * np.median(np.abs(res[q]))
            ft = F["04"][e, kt]
            dmag = -2.5 * np.log10(ft / tf) - zp[q] if (ft > 0 and tf > 0) else np.nan
            r = C.iloc[e]
            rows.append(dict(id=tid, filt=filt, exp=r.exp, det=r.det, mjd=r.mjd, x=round(float(XY[e, kt, 0] + S[e]["org"][0] - HALF), 2), y=round(float(XY[e, kt, 1] + S[e]["org"][1] - HALF), 2),
                             is_ref=bool(e == e0), flux04=ft, flux04_norm=ft * 10 ** (0.4 * zp[q]), ferr_formal_norm=ferr[e] * 10 ** (0.4 * zp[q]), dmag=dmag, err_comp=sc, zp=zp[q],
                             zp_err=scall / np.sqrt(len(ci)), ncomp=len(ci), nsim=int(sim.sum()), f02_f04=F["02"][e, kt] / ft if ft > 0 else np.nan, f08_f04=F["08"][e, kt] / ft if ft > 0 else np.nan,
                             ndq=ndq[e], astrom_rms_px=arms[e], n_astrom=an[e], snr_formal=ft / ferr[e]))
    O = pd.DataFrame(rows)
    # error of a single measurement relative to the reference exposure: comparison-star scatter (which already contains the
    # reference exposure's own noise), floor 0.005 mag; for the reference exposure itself the median of the others / sqrt(2)
    for filt, g in O.groupby("filt"):
        med = np.nanmedian(g.err_comp)
        O.loc[g.index, "err"] = np.sqrt(np.where(g.is_ref, (med if np.isfinite(med) else 0.03) / np.sqrt(2), g.err_comp.fillna(med)) ** 2 + g.zp_err ** 2 + 0.005 ** 2)
    # absolute scale: catalogue 0.4" aperture AB magnitudes of the comparison stars in the reference exposure of each filter
    for filt, kz in keepz.items():
        e0 = [e for e in kz["E"] if O[(O.filt == filt) & O.is_ref].exp.iloc[0] == C.exp[e] and O[(O.filt == filt) & O.is_ref].det.iloc[0] == C.det[e]][0]
        pos = {c: k for k, c in enumerate(inner)}
        cat = S[e0]["cat"]; tr = cKDTree(cat[:, :2]); d, j = tr.query(XY[e0][[pos[c] for c in kz["comp"]]], distance_upper_bound=0.6)
        m = np.isfinite(d) & (cat[np.minimum(j, len(cat) - 1), 4] > 0)
        zabs = np.median(abmag(cat[j[m], 4]) + 2.5 * np.log10(kz["fref"][m])) if m.sum() >= 5 else np.nan
        sel = O.filt == filt
        O.loc[sel, "zp_abs"] = zabs; O.loc[sel, "n_zp_abs"] = int(m.sum())
        with np.errstate(all="ignore"):
            O.loc[sel, "mag"] = zabs - 2.5 * np.log10(O.flux04_norm[sel])
            O.loc[sel, "maglim3"] = zabs - 2.5 * np.log10(3 * O.ferr_formal_norm[sel])
    O = O.sort_values(["filt", "mjd", "det"]).reset_index(drop=True)
    O.to_csv(os.path.join(OUT, f"forced_{tid}.csv"), index=False)
    np.savez_compressed(os.path.join(OUT, f"forced_{tid}.npz"), M=M, inner=inner, it=it, F04=F["04"], F02=F["02"], F08=F["08"], XY=XY, exp=C.exp.values, det=C.det.values, filt=C.filt.values, mjd=C.mjd.values,
                        keep=np.array(keepz, dtype=object), Mflux=Mflux)
    return O, C, S, M, inner, it, F, XY, keepz


if __name__ == "__main__":
    tid, ra0, dec0, cov = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
    filters = sys.argv[5] if len(sys.argv) > 5 else "all"; maxper = int(sys.argv[6]) if len(sys.argv) > 6 else 0
    O = run(tid, ra0, dec0, cov, filters, maxper)[0]
    pd.set_option("display.width", 250)
    print(O[["filt", "exp", "det", "mjd", "is_ref", "dmag", "err", "mag", "maglim3", "snr_formal", "ncomp", "nsim", "zp", "f02_f04", "f08_f04", "ndq", "astrom_rms_px", "n_astrom"]].round(3).to_string(index=False))
