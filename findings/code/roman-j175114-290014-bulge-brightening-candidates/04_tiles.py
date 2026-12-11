"""Multi-date differential photometry at catalogue level, one sky tile at a time.

 1. master list of the tile from the F213 catalogues of the good epochs (order E3, E2, E5): detections are matched at
    0.06" after removing each unit's median offset; unmatched detections start new entries.  E1 never adds entries.
 2. every unit of every filter is matched to the master list (0.06"; 0.12" for E1) -> matrices star x unit of PSF and
    0.4"-aperture magnitudes.
 3. per filter: zero point of each unit relative to the per-star reference magnitude (median over units), solved
    iteratively; then a local zero point in 4x4 sub-cells of the tile (1.5') and a magnitude-dependent median trend
    (0.5 mag bins).  The robust scatter of the residuals in each magnitude bin is the empirical single-measurement
    error of that unit (sigma_emp); photon errors are negligible in these catalogues.
 4. per star, filter and epoch (a, b halves = even / odd exposures in time order): inverse-variance mean (median for n >= 3) of the residuals of units with
    sigma_emp < 0.25 mag, its error, the number of units (n_) and of units whose footprint covers the star (c_), the same for the two interleaved halves of the units
    (a, b: split-date control) and the 0.4"-aperture version.
Only measurements passing the quality mask of load_unit() enter steps 3-4 (n_ counts them; nt_ counts all matched
detections).  Photometry used: PSF flux for E2-E5, 0.4" aperture flux for E1 (PSF fits fail on the smeared 09-15/16 exposures).
Output: work/bulge2/tiles/<tile>.npz and a per-unit quality table work/bulge2/tiles/<tile>_units.csv
Usage: 04_tiles.py NPROC [tile ...]"""
import os, sys, json, time, warnings, numpy as np, pandas as pd
from multiprocessing import Pool
from scipy.spatial import cKDTree
from matplotlib.path import Path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
warnings.simplefilter("ignore")
SATOK = os.environ.get("BULGE2_SATOK", "0") == "1"       # amendment 3 (bright channel): keep measurements flagged saturated
OUT = os.path.join(WORK, "tiles_sat" if SATOK else "tiles"); os.makedirs(OUT, exist_ok=True)
TJ = json.load(open(os.path.join(WORK, "tiles.json"))); TS, RA0, DEC0 = TJ["TS"], TJ["RA0"], TJ["DEC0"]
U = pd.read_csv(os.path.join(WORK, "units.csv")).fillna({"path": ""})
FE = [("F213", "E1"), ("F213", "E2"), ("F213", "E3"), ("F213", "E5"), ("F184", "E3"), ("F184", "E5"), ("F062", "E3"), ("F062", "E5"),
      ("F146", "E1"), ("F146", "E2"), ("F087", "E1"), ("F087", "E2")]
FILTS = ["F213", "F184", "F062", "F146", "F087"]
MARG = 3.0        # arcsec margin around the tile when loading detections
R_MATCH = 0.06; R_MATCH_E1 = 0.12; R_OFF = 0.20
MAGBINS = np.arange(13.0, 23.01, 0.5)
SIG_MAX = 0.25
mad = lambda x: 1.4826 * np.nanmedian(np.abs(x - np.nanmedian(x)))


def rowmed(X):
    """Row-wise median ignoring NaN (NaN for empty rows); avoids numpy's per-row warning path."""
    S = np.sort(X, axis=1); n = np.isfinite(S).sum(1); r = np.arange(len(S))
    lo = S[r, np.maximum((n - 1) // 2, 0)]; hi = S[r, np.maximum(n // 2, 0)]
    out = 0.5 * (lo + hi); out[n == 0] = np.nan
    return out
_lc_cache = {}


def load_unit(u, ra_c, dec_c, half):
    """Detections of one unit inside the tile (+margin): tangent-plane x, y (arcsec), psf mag, ap4 mag, and the
    measurement-quality mask `clean` (amendment 1 of cuts.json; always True on E1, whose images are smeared):
    not saturated (image_flags bit 2), >= 30 px from the detector edge, |roundness1| <= 0.6, sharpness within 0.15 of
    the unit median, PSF-fit residual psf_gof/psf_flux <= 1e-3 (F213, F184) or <= 10 x the unit median in the star's
    1-mag bin (F062, F087).  The F146 light-curve matrices carry no psf_gof: flag, edge, roundness, sharpness only."""
    if u.src == "cat":
        p = u.path or catpath(u.exp, u.det, u.filt)
        if not p:
            return None
        z = np.load(p); ra = z["ra_psf"]; dec = z["dec_psf"]
        get = lambda k: z[k]
    else:
        if u.path not in _lc_cache:
            if len(_lc_cache) > 6:
                _lc_cache.clear()
            zz = np.load(u.path); _lc_cache[u.path] = {k: zz[k] for k in ("ra", "dec", "x", "y", "psf_flux", "aper04_flux", "image_flags", "sharpness", "roundness1")}
        z = _lc_cache[u.path]; ra = z["ra"]; dec = z["dec"]
        get = lambda k: z[k][:, u.col]
    x = (ra - ra_c) * np.cos(np.radians(dec_c)) * 3600; y = (dec - dec_c) * 3600
    m = (np.abs(x) < half + MARG) & (np.abs(y) < half + MARG)
    if m.sum() < 20:
        return None
    psf = get("psf_flux")[m].astype(float); ap4 = get("aper04_flux")[m].astype(float)
    ok = np.isfinite(psf) | np.isfinite(ap4)
    with np.errstate(all="ignore"):
        d = dict(x=x[m][ok], y=y[m][ok], psf=np.where(psf[ok] > 0, 31.4 - 2.5 * np.log10(psf[ok]), np.nan),
                 ap4=np.where(ap4[ok] > 0, 31.4 - 2.5 * np.log10(ap4[ok]), np.nan))
    n = len(d["x"])
    if u.ep == "E1":
        d["clean"] = np.ones(n, bool); return d
    with np.errstate(all="ignore"):
        if u.src == "cat":
            xd = z["x_psf"][m][ok]; yd = z["y_psf"][m][ok]
        else:
            xd = z["x"][m][ok]; yd = z["y"][m][ok]
        sh = get("sharpness")[m][ok]; rd = get("roundness1")[m][ok]; fl = get("image_flags")[m][ok]
        cl = (((fl & 2) == 0) | SATOK) & (xd >= 30) & (xd <= 4058) & (yd >= 30) & (yd <= 4058) & (np.abs(rd) <= 0.6) & (np.abs(sh - np.nanmedian(sh)) <= 0.15)
        if u.src == "cat":
            gn = z["psf_gof"][m][ok] / psf[ok]
            if u.filt in ("F213", "F184"):
                cl &= gn <= 1e-3
            else:
                thr = np.full(n, 10 * np.nanmedian(gn)); mb = np.floor(d["psf"])
                for b in np.unique(mb[np.isfinite(mb)]):
                    k = mb == b
                    if k.sum() >= 30:
                        thr[k] = 10 * np.nanmedian(gn[k])
                cl &= gn <= thr
    d["clean"] = cl
    return d


def match(tree, mxy, d, r_final, bright):
    """Offset-corrected nearest-neighbour match of detections d to the master tree.  Returns (index into master or -1), offset, n, astrometric MAD."""
    xy = np.c_[d["x"], d["y"]]; off = np.zeros(2)
    b = bright if bright.sum() > 30 else np.ones(len(xy), bool)
    for r in (R_OFF, 0.10):
        dd, j = tree.query(xy[b] - off, distance_upper_bound=r)
        k = np.isfinite(dd)
        if k.sum() < 15:
            return None
        off = off + np.median(xy[b][k] - off - mxy[j[k]], 0)
    dd, j = tree.query(xy - off, distance_upper_bound=r_final)
    k = np.isfinite(dd); j = np.where(k, j, -1)
    # uniqueness: keep the closest detection for each master entry
    o = np.argsort(dd); first = np.zeros(len(j), bool)
    _, ui = np.unique(j[o], return_index=True); first[o[ui]] = True
    j[~first] = -1
    return j, off, int((j >= 0).sum()), float(np.median(dd[j >= 0])) if (j >= 0).any() else np.nan


def run_tile(tile):
    out = os.path.join(OUT, tile + ".npz")
    if os.path.exists(out):
        return tile, 0, "skip"
    t0 = time.time()
    ix, iy = map(int, tile.split("_"))
    ra_c = RA0 + (ix + 0.5) * TS / C0; dec_c = DEC0 + (iy + 0.5) * TS; half = TS * 1800
    units = U.iloc[TJ["tiles"][tile]]
    D = {}
    for k, u in zip(units.index, units.itertuples()):
        d = load_unit(u, ra_c, dec_c, half)
        if d is not None:
            D[k] = d
    # ---- 1. master from F213 E3, E2, E5
    mxy = np.zeros((0, 2)); msrc = []
    order = [k for ep in ("E3", "E2", "E5") for k in units.index[(units.filt == "F213") & (units.ep == ep)] if k in D]
    order.sort(key=lambda k: (("E3", "E2", "E5").index(U.ep[k]), -len(D[k]["x"])))
    for k in order:
        d = D[k]; xy = np.c_[d["x"], d["y"]]
        if len(mxy) < 50:
            new = np.isfinite(d["psf"]); off = np.zeros(2)
            if len(mxy):
                tr = cKDTree(mxy); dd, _ = tr.query(xy, distance_upper_bound=R_MATCH); new &= ~np.isfinite(dd)
        else:
            tr = cKDTree(mxy); res = match(tr, mxy, d, R_MATCH, d["psf"] < 19.0)
            if res is None:
                continue
            j, off = res[0], res[1]
            new = (j < 0) & np.isfinite(d["psf"])
            # a new entry must not sit within the match radius of an existing one (duplicate detections)
            dd, _ = tr.query(xy - off, distance_upper_bound=R_MATCH); new &= ~np.isfinite(dd)
        mxy = np.vstack([mxy, xy[new] - off])
    if len(mxy) < 50:
        np.savez(out, n=0); return tile, 0, "empty"
    tree = cKDTree(mxy); N = len(mxy)
    # ---- 2. match every unit
    cols = {f: [] for f in FILTS}; P = {f: [] for f in FILTS}; A = {f: [] for f in FILTS}; TA = {f: [] for f in FILTS}; qrows = []
    for k, u in zip(units.index, units.itertuples()):
        if k not in D:
            continue
        d = D[k]; prim = d["ap4"] if u.ep == "E1" else d["psf"]
        res = match(tree, mxy, d, R_MATCH_E1 if u.ep == "E1" else R_MATCH, prim < 19.0)
        if res is None or res[2] < 30:
            qrows.append(dict(tile=tile, unit=k, filt=u.filt, ep=u.ep, exp=u.exp, det=u.det, ndet=len(d["x"]), nmatch=0)); continue
        j, off, nm, amad = res
        p = np.full(N, np.nan); a = np.full(N, np.nan); g = (j >= 0) & d["clean"]
        p[j[g]] = prim[g]; a[j[g]] = d["ap4"][g]
        ta = np.zeros(N, bool); ta[j[j >= 0]] = True
        cols[u.filt].append(k); P[u.filt].append(p); A[u.filt].append(a); TA[u.filt].append(ta)
        qrows.append(dict(tile=tile, unit=k, filt=u.filt, ep=u.ep, exp=u.exp, det=u.det, ndet=len(d["x"]), nmatch=nm, nclean=int(g.sum()), offx=off[0], offy=off[1], ast_mad=amad))
    Q = pd.DataFrame(qrows).set_index("unit")
    mra = ra_c + mxy[:, 0] / 3600 / np.cos(np.radians(dec_c)); mdec = dec_c + mxy[:, 1] / 3600
    COV = {}
    for f in FILTS:
        for k in cols[f]:
            pth = Path(np.array(U.poly[k].split(), float).reshape(4, 2))
            COV[k] = pth.contains_points(np.c_[mra, mdec])
    inside = (np.abs(mxy[:, 0]) <= half) & (np.abs(mxy[:, 1]) <= half)
    cx = np.clip(((mxy[:, 0] + half) / (2 * half) * 4).astype(int), 0, 3); cy = np.clip(((mxy[:, 1] + half) / (2 * half) * 4).astype(int), 0, 3)
    cell = cx * 4 + cy
    res_out = dict(n=int(inside.sum()))
    bc = 0.5 * (MAGBINS[1:] + MAGBINS[:-1])
    for f in FILTS:
        if not cols[f]:
            continue
        M = np.array(P[f]).T; A4 = np.array(A[f]).T; ks = np.array(cols[f]); eps = U.ep.values[ks]; mjd = U.mjd.values[ks]
        nU = len(ks); good = eps != "E1"
        if good.sum() == 0:
            good[:] = True
        SIG = np.full(M.shape, np.nan)
        for which, X in (("psf", M), ("ap4", A4)):
            zp = np.zeros(nU)
            for it in range(3):
                ref = rowmed(np.where(good[None, :], X - zp[None, :], np.nan))
                noref = ~np.isfinite(ref)
                if noref.any():
                    ref[noref] = rowmed((X - zp[None, :])[noref])
                br = (ref > 15.0) & (ref < 19.5)
                for q in range(nU):
                    v = (X[:, q] - ref)[br]
                    if np.isfinite(v).sum() > 20:
                        zp[q] = np.nanmedian(v)
            X -= zp[None, :]
            # local zero point in sub-cells, then magnitude trend; two passes with the reference recomputed
            for it in range(2):
                ref = rowmed(np.where(good[None, :], X, np.nan))
                noref = ~np.isfinite(ref)
                if noref.any():
                    ref[noref] = rowmed(X[noref])
                br = (ref > 15.0) & (ref < 19.5)
                bi = np.clip(np.digitize(ref, MAGBINS) - 1, 0, len(bc) - 1)
                for q in range(nU):
                    r = X[:, q] - ref; fin = np.isfinite(r)
                    for c in range(16):
                        s = fin & br & (cell == c)
                        if s.sum() >= 40:
                            X[cell == c, q] -= np.median(r[s])
                    r = X[:, q] - ref
                    med = np.full(len(bc), np.nan); sg = np.full(len(bc), np.nan)
                    for b in range(len(bc)):
                        s = fin & (bi == b)
                        if s.sum() >= 30:
                            med[b] = np.median(r[s]); sg[b] = 1.4826 * np.median(np.abs(r[s] - med[b]))
                    okb = np.isfinite(med)
                    if okb.sum() >= 2:
                        X[:, q] -= np.interp(ref, bc[okb], med[okb])
                        if which == "psf" and it == 1:
                            SIG[:, q] = np.interp(ref, bc[okb], sg[okb])
                            Q.loc[ks[q], "sig17"] = float(np.interp(17.0, bc[okb], sg[okb])); Q.loc[ks[q], "sig19"] = float(np.interp(19.0, bc[okb], sg[okb]))
                    elif okb.sum() == 1 and which == "psf" and it == 1:
                        SIG[:, q] = sg[okb][0]
            if which == "psf":
                Q.loc[ks, "zp"] = zp
        ref = rowmed(np.where(good[None, :], M, np.nan))
        noref = ~np.isfinite(ref); ref[noref] = rowmed(M[noref]) if noref.any() else ref[noref]
        refa = rowmed(np.where(good[None, :], A4, np.nan))
        R = M - ref[:, None]; RA4 = A4 - refa[:, None]
        SIG = np.maximum(SIG, 0.008)
        use = np.isfinite(R) & (SIG < SIG_MAX)
        res_out[f"ref_{f}"] = ref[inside].astype(np.float32); res_out[f"refap_{f}"] = refa[inside].astype(np.float32)
        res_out[f"nall_{f}"] = np.isfinite(R).sum(1)[inside].astype(np.int16)
        chi_w = np.zeros(N); dof_w = np.zeros(N)
        for (ff, ep) in FE:
            if ff != f:
                continue
            e = np.nonzero(eps == ep)[0]
            if len(e) == 0:
                continue
            e = e[np.argsort(mjd[e])]
            def comb(ee):
                u_ = use[:, ee]; w = np.where(u_, 1.0 / SIG[:, ee] ** 2, 0.0); sw = w.sum(1); n = u_.sum(1)
                with np.errstate(all="ignore"):
                    mean = np.nansum(np.where(u_, R[:, ee], 0.0) * w, 1) / sw
                    medv = rowmed(np.where(u_, R[:, ee], np.nan))
                    val = np.where(n >= 3, medv, mean); sig = np.where(n >= 3, 1.2533, 1.0) / np.sqrt(sw)
                val[n == 0] = np.nan; sig[n == 0] = np.nan
                return val, sig, n
            val, sig, n = comb(e)
            rk = np.unique(mjd[e], return_inverse=True)[1]          # exposure rank in time (units of one exposure share it)
            va, _, na = comb(e[rk % 2 == 0])
            vb, _, nb = comb(e[rk % 2 == 1]) if (rk % 2 == 1).any() else (np.full(N, np.nan), None, np.zeros(N, int))
            with np.errstate(all="ignore"):
                apv = rowmed(np.where(use[:, e], RA4[:, e], np.nan))
                ea, eb = e[rk % 2 == 0], e[rk % 2 == 1]
                apa = rowmed(np.where(use[:, ea], RA4[:, ea], np.nan))
                apb = rowmed(np.where(use[:, eb], RA4[:, eb], np.nan)) if len(eb) else np.full(N, np.nan)
                res_out[f"apa_{f}_{ep}"] = apa[inside].astype(np.float16); res_out[f"apb_{f}_{ep}"] = apb[inside].astype(np.float16)
                c2 = np.nansum(np.where(use[:, e], ((R[:, e] - val[:, None]) / SIG[:, e]) ** 2, 0.0), 1)
            chi_w += np.where(n >= 2, c2, 0); dof_w += np.where(n >= 2, n - 1, 0)
            tag = f"{f}_{ep}"
            res_out["r_" + tag] = val[inside].astype(np.float16); res_out["s_" + tag] = sig[inside].astype(np.float16)
            res_out["n_" + tag] = n[inside].astype(np.int8)
            res_out["c_" + tag] = np.sum([COV[ks[q]] for q in e], 0)[inside].astype(np.int8)
            res_out["nt_" + tag] = np.sum([TA[f][q] for q in e], 0)[inside].astype(np.int8)       # matched detections, clean or not
            res_out["ra_" + tag] = va[inside].astype(np.float16); res_out["rb_" + tag] = vb[inside].astype(np.float16)
            res_out["ap_" + tag] = apv[inside].astype(np.float16)
        with np.errstate(all="ignore"):
            res_out[f"q_{f}"] = np.where(dof_w > 0, np.sqrt(chi_w / dof_w), np.nan)[inside].astype(np.float32)
    # ---- crowding of each master star (F213 reference flux of neighbours)
    rf = res_out.get("ref_F213")
    refall = np.full(N, np.nan)
    if rf is not None:
        refall[inside] = rf
        # need reference of non-inside stars too: recompute cheaply from P
        Mfull = np.array(P["F213"]).T
        refall = np.where(np.isfinite(refall), refall, rowmed(Mfull))
    fl = np.where(np.isfinite(refall), 10 ** (-0.4 * (refall - 20.0)), 0.0)
    dd, jj = tree.query(mxy, k=2); nnd = dd[:, 1]; nnr = fl[jj[:, 1]] / np.maximum(fl, 1e-9)
    pairs = tree.query_pairs(0.5, output_type="ndarray")
    s05 = np.zeros(N)
    if len(pairs):
        np.add.at(s05, pairs[:, 0], fl[pairs[:, 1]]); np.add.at(s05, pairs[:, 1], fl[pairs[:, 0]])
    res_out["ra"] = (ra_c + mxy[inside, 0] / 3600 / np.cos(np.radians(dec_c))); res_out["dec"] = dec_c + mxy[inside, 1] / 3600
    res_out["nn_d"] = nnd[inside].astype(np.float32); res_out["nn_fr"] = nnr[inside].astype(np.float32)
    res_out["crowd05"] = (s05 / np.maximum(fl, 1e-9))[inside].astype(np.float32)
    np.savez_compressed(out + ".tmp.npz", **res_out); os.replace(out + ".tmp.npz", out)
    Q.reset_index().to_csv(os.path.join(OUT, tile + "_units.csv"), index=False)
    return tile, int(inside.sum()), f"ok {time.time()-t0:.0f}s"


if __name__ == "__main__":
    nproc = int(sys.argv[1]); tiles = sys.argv[2:] or sorted(TJ["tiles"])
    t0 = time.time(); n = 0
    with Pool(nproc) as p:
        for tile, ns, st in p.imap_unordered(run_tile, tiles):
            n += 1
            if n % 25 == 0 or len(tiles) < 10:
                print(f"{n}/{len(tiles)} {tile} {ns} {st} {time.time()-t0:.0f}s", flush=True)
    print("FINISHED", n, f"{time.time()-t0:.0f}s", flush=True)
