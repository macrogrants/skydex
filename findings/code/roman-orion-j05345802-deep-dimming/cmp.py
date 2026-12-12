"""Comparison engine: Roman master list against one archival catalogue (RULES sections 2, 4, 5, 6).
Library; used by 05_calibrate.py (blind aggregate statistics) and 06_select.py (selection, controls, injections).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import pandas as pd
from scipy.spatial import cKDTree
import arch

ROMAN_EPOCH = dict(orion=2026.769, carina=2026.810, p1019=2026.876, p1053=2026.745)
# ordered Roman filter pairs (f1 nearest the band, f2 for the colour) per field and archival band
PAIRS = {
    "orion": dict(J=[("f106", "f158"), ("f106", "f146"), ("f146", "f213")], H=[("f158", "f213"), ("f158", "f106"), ("f146", "f213")],
                  K=[("f213", "f158"), ("f213", "f146"), ("f213", "f106")],
                  Z=[("f106", "f158"), ("f106", "f146")], Y=[("f106", "f158"), ("f106", "f146")]),
    "carina": dict(J=[("f129", "f158"), ("f129", "f106"), ("f106", "f158")], H=[("f158", "f129"), ("f158", "f213"), ("f184", "f129")],
                   K=[("f213", "f158"), ("f213", "f184"), ("f184", "f158")], Z=[("f087", "f106"), ("f106", "f129")], Y=[("f106", "f129"), ("f106", "f087")]),
    "p1019": dict(J=[("f106", "f158")], H=[("f158", "f184"), ("f158", "f106")], K=[("f184", "f158")], Z=[("f106", "f158")], Y=[("f106", "f158")]),
    "p1053": dict(J=[("f129", "f184")], H=[("f184", "f129")], K=[("f184", "f129")]),
}
ONEFILT = {  # single-filter fallback (label 1filt)
    "orion": dict(J="f106", H="f158", K="f213", Z="f106", Y="f106"), "carina": dict(J="f129", H="f158", K="f213", Z="f087", Y="f106"),
    "p1019": dict(J="f106", H="f158", K="f184", Z="f106", Y="f106"), "p1053": dict(J="f129", H="f184", K="f184"),
}


def load_master(field):
    M = pd.read_parquet(os.path.join(W, "master", field + "_master.parquet"))
    filts = sorted(c[2:] for c in M.columns if c.startswith("f_f"))
    # keep only sources seen in at least 2 exposures of some filter, or flagged saturated (single detections are mostly noise)
    keep = np.zeros(len(M), bool)
    for f in filts:
        keep |= (np.nan_to_num(M["nexp_" + f].values) >= 2) | (np.nan_to_num(M["sat_" + f].values) > 0)
    M = M[keep].reset_index(drop=True)
    info = {}
    for f in filts:
        fl = M["f_" + f].values.astype(float); n = np.nan_to_num(M["nexp_" + f].values).astype(int); cov = M["cov_" + f].values
        with np.errstate(all="ignore"):
            snr = fl / M["e_" + f].values
            m = ab(fl); m4 = ab(M["a4_" + f].values.astype(float))
            sat = np.nan_to_num(M["sat_" + f].values) > 0
            det = (n >= 2) & (n >= 0.5 * cov) & (fl > 0)
            ref = det & ~sat & (snr > 50) & np.isfinite(m4)
            apoff = float(np.nanmedian((m - m4)[ref])) if ref.sum() > 20 else 0.0
            okap = np.abs(m - m4 - apoff) < 0.3
            shortvar = (M["fmax_" + f].values / M["fmin_" + f].values) >= 1.5
        M["m_" + f] = m; M["snr_" + f] = snr; M["det_" + f] = det; M["isat_" + f] = sat & (n >= 1)
        M["use_" + f] = det & (snr >= 10) & okap             # amendment 2: the SATURATED bit is a label, not a veto
        M["shortvar_" + f] = shortvar & det
        bk = M["bkg_" + f].values.astype(float)
        info[f] = dict(apoff=apoff, bkg90=float(np.nanpercentile(bk[det], 90)) if det.sum() else np.nan, ndet=int(det.sum()), nuse=int(M["use_" + f].sum()))
        M["neb_" + f] = bk > info[f]["bkg90"]
    M.attrs["filts"] = filts; M.attrs["info"] = info
    return M


class Field:
    def __init__(self, field, M=None):
        self.field = field
        self.M = load_master(field) if M is None else M
        self.filts = self.M.attrs["filts"]
        self.ra0 = float(self.M.ra.median()); self.dec0 = float(self.M.dec.median()); self.cosd = np.cos(np.radians(self.dec0))
        anydet = np.zeros(len(self.M), bool)
        for f in self.filts: anydet |= self.M["det_" + f].values | self.M["isat_" + f].values
        self.sel = np.flatnonzero(anydet)                 # master sources that count as real in at least one filter
        self.xy = self.proj(self.M.ra.values[self.sel], self.M.dec.values[self.sel])
        self.tree = cKDTree(self.xy)
        self._gaia = None

    def proj(self, ra, dec):
        """Local plane coordinates in arcsec (fields are < 3 deg across; distortion of this projection is < 0.1% there)."""
        return np.c_[(np.asarray(ra) - self.ra0) * np.cos(np.radians(np.asarray(dec))) * 3600.0, (np.asarray(dec) - self.dec0) * 3600.0]

    # ---------------------------------------------------------------- proper motion
    def gaia(self):
        if self._gaia is None:
            g = pd.read_parquet(os.path.join(W, "arch", self.field, "gaia.parquet"))
            for c in ("RA_ICRS", "DE_ICRS", "pmRA", "pmDE", "Plx", "Gmag", "RUWE"):
                g[c] = pd.to_numeric(g[c], errors="coerce")
            self._gaia = g.reset_index(drop=True)
        return self._gaia

    def predict(self, A, epoch_arch):
        """Predicted (ra, dec) at the Roman epoch; Gaia DR3 proper motion where the archival source matches within 0.5 arcsec at
        the archival epoch. Returns ra, dec, gaia row index (-1 if none), total proper motion (mas/yr, nan if none)."""
        g = self.gaia()
        pmra = np.nan_to_num(g.pmRA.values); pmde = np.nan_to_num(g.pmDE.values)
        gi = np.full(len(A), -1); ra = A.ra.values.copy(); dec = A.dec.values.copy(); pm = np.full(len(A), np.nan)
        ep = np.asarray(epoch_arch, float)
        ep = np.where(np.isfinite(ep), ep, np.nanmedian(ep))
        # Gaia positions at the median archival epoch are accurate enough for a 0.5 arcsec match unless pm > ~0.2 arcsec/yr * spread
        e0 = float(np.nanmedian(ep))
        cg = np.cos(np.radians(g.DE_ICRS.values))
        gra = g.RA_ICRS.values + pmra * (e0 - 2016.0) / 3.6e6 / cg; gde = g.DE_ICRS.values + pmde * (e0 - 2016.0) / 3.6e6
        t = cKDTree(self.proj(gra, gde)); dd, ii = t.query(self.proj(A.ra.values, A.dec.values), distance_upper_bound=0.5)
        ok = np.isfinite(dd)
        gi[ok] = ii[ok]
        dt = ROMAN_EPOCH[self.field] - 2016.0
        ra[ok] = g.RA_ICRS.values[ii[ok]] + pmra[ii[ok]] * dt / 3.6e6 / cg[ii[ok]]
        dec[ok] = g.DE_ICRS.values[ii[ok]] + pmde[ii[ok]] * dt / 3.6e6
        pm[ok] = np.hypot(g.pmRA.values[ii[ok]], g.pmDE.values[ii[ok]])
        return ra, dec, gi, pm

    # ---------------------------------------------------------------- beam sums
    def beams(self, ra, dec, rbeam, flux_scale=None):
        """For positions (ra, dec): per filter the beam sum, primary index, ring sum, flags.  flux_scale: optional dict
        filter -> array over master rows multiplying the fluxes (injections)."""
        P = self.proj(ra, dec); n = len(P)
        ta = cKDTree(P)
        S = ta.sparse_distance_matrix(self.tree, 2 * rbeam, output_type="coo_matrix")
        i = S.row; j = self.sel[S.col]; d = S.data
        inb = d <= rbeam
        out = pd.DataFrame(index=np.arange(n))
        M = self.M
        nb = np.bincount(i[inb], minlength=n); out["nbeam"] = nb
        for f in self.filts:
            fl = np.where(M["det_" + f].values | M["isat_" + f].values, np.nan_to_num(M["f_" + f].values.astype(float)), 0.0)
            if flux_scale is not None and f in flux_scale: fl = fl * flux_scale[f]
            w = fl[j]
            bs = np.bincount(i[inb], weights=w[inb], minlength=n)
            ring = np.bincount(i[~inb], weights=w[~inb], minlength=n)
            # primary = brightest in the beam
            prim = np.full(n, -1); pf = np.zeros(n)
            o = np.lexsort((w[inb], i[inb]))             # sorted by i then flux ascending: last of each group is the brightest
            ii = i[inb][o]; jj = j[inb][o]; ww = w[inb][o]
            last = np.flatnonzero(np.r_[ii[1:] != ii[:-1], True]) if len(ii) else np.array([], int)
            prim[ii[last]] = jj[last]; pf[ii[last]] = ww[last]
            has = (prim >= 0) & (pf > 0)
            prim[~has] = -1
            pi = np.where(has, prim, 0)
            sat = np.bincount(i[inb], weights=M["isat_" + f].values[j[inb]].astype(float), minlength=n) > 0
            out["bs_" + f] = np.where(has, bs, np.nan); out["prim_" + f] = prim; out["ring_" + f] = ring
            out["sat_" + f] = sat
            out["use_" + f] = has & M["use_" + f].values[pi]
            out["snr_" + f] = np.where(has, M["snr_" + f].values[pi], np.nan)
            out["e_" + f] = np.where(has, 1.0857 / np.maximum(M["snr_" + f].values[pi], 1e-3), np.nan)
            out["shortvar_" + f] = has & M["shortvar_" + f].values[pi]
            out["neb_" + f] = has & M["neb_" + f].values[pi]
            out["ext_" + f] = np.where(has, np.nan_to_num(M["ext_" + f].values[pi]), np.nan)
            out["fwhm_" + f] = np.where(has, M["fwhm_" + f].values[pi], np.nan)
            out["bkg_" + f] = np.where(has, M["bkg_" + f].values[pi], np.nan)
            others = bs - pf + ring
            out["iso_" + f] = has & (others < 0.05 * pf)
            out["ringamb_" + f] = has & (ring > 0.20 * bs)
            with np.errstate(all="ignore"):
                out["mab_" + f] = ab(out["bs_" + f].values)
        return out

    def m5(self, ra, dec, f, k=50):
        """Local Roman 5-sigma limit (AB) in filter f: median over the k nearest master sources detected in f."""
        M = self.M; s = np.flatnonzero(M["det_" + f].values)
        t = cKDTree(self.proj(M.ra.values[s], M.dec.values[s]))
        dd, ii = t.query(self.proj(ra, dec), k=k)
        lim = ab(5 * M["e_" + f].values[s].astype(float))
        return np.median(lim[ii], axis=1), dd[:, -1]

    def coverage(self, ra, dec, f):
        """Number of exposures of filter f covering each position (12 px margin), from the polynomial WCS fits."""
        z = np.load(os.path.join(W, "master", self.field + "_wcsfit.npz"), allow_pickle=True)
        n = np.zeros(len(ra), int); ra = np.asarray(ra); dec = np.asarray(dec)
        P = self.proj(ra, dec); t = cKDTree(P)
        for k in np.flatnonzero(z["filt"] == f):
            rc, dc = z["rc"][k], z["dc"][k]
            near = np.array(t.query_ball_point(self.proj([rc], [dc])[0], 380.0), int)
            if len(near) == 0: continue
            u = (ra[near] - rc) * np.cos(np.radians(dc)) * 20.0; v = (dec[near] - dc) * 20.0
            A = np.stack([u ** a * v ** b for a in range(4) for b in range(4 - a)], axis=1)
            x = A @ z["cx"][k]; y = A @ z["cy"][k]
            n[near[(x > 12) & (x < 4075) & (y > 12) & (y < 4075)]] += 1
        return n


# -------------------------------------------------------------------- colour transformation and scatter tables
def fit_poly(C, y, deg=2, nit=6):
    ok = np.isfinite(C) & np.isfinite(y)
    for _ in range(nit):
        co = np.polyfit(C[ok], y[ok], deg)
        r = y - np.polyval(co, C)
        s = 1.4826 * np.nanmedian(np.abs(r[ok] - np.nanmedian(r[ok])))
        ok = np.isfinite(C) & np.isfinite(y) & (np.abs(r - np.nanmedian(r[ok])) < 3 * max(s, 0.01))
    return co, s, ok


def robust_sigma(x):
    x = x[np.isfinite(x)]
    return 1.4826 * np.median(np.abs(x - np.median(x))) if len(x) else np.nan


def local_zp(xy_cal, res_cal, xy, k=50, rmax=300.0, nmin=20):
    """Median residual of the k nearest calibrators (at least nmin within rmax arcsec); nan otherwise."""
    if len(xy_cal) < nmin: return np.zeros(len(xy)), np.zeros(len(xy), int)
    t = cKDTree(xy_cal); k = min(k, len(xy_cal))
    dd, ii = t.query(xy, k=k)
    r = np.where(dd <= rmax, res_cal[ii], np.nan)
    cnt = np.isfinite(r).sum(1)
    zp = np.nanmedian(np.where(cnt[:, None] >= nmin, r, 0.0), axis=1)
    zp[cnt < nmin] = np.nan
    return zp, cnt


def synth(field, bm, band, cal, filts):
    """Transformed Roman magnitude in archival band `band` from beam sums (first usable filter pair, then single filter).
    Returns msyn, which (pair index, 9 = single filter, -1 = none), e_rom, f1 used (array of str), colour-extrapolated flag."""
    n = len(bm); msyn = np.full(n, np.nan); which = np.full(n, -1); erom = np.full(n, np.nan); cext = np.zeros(n, bool)
    f1used = np.array([""] * n, dtype=object)
    cb = cal["bands"].get(band, {})
    for k, (f1, f2) in enumerate(PAIRS[field].get(band, [])):
        pc = cb.get("pairs", {}).get(str(k))
        if pc is None or f1 not in filts or f2 not in filts: continue
        ok = bm["use_" + f1].values & bm["use_" + f2].values & (which < 0)
        if not ok.any(): continue
        C = (bm["mab_" + f1].values - bm["mab_" + f2].values)[ok]
        Cc = np.clip(C, pc["cmin"], pc["cmax"])
        msyn[ok] = bm["mab_" + f1].values[ok] + np.polyval(pc["coef"], Cc)
        cext[ok] = (C < pc["cmin"] - 0.2) | (C > pc["cmax"] + 0.2)
        erom[ok] = np.hypot(bm["e_" + f1].values[ok] * (1 + abs(pc["coef"][-2])), bm["e_" + f2].values[ok] * abs(pc["coef"][-2]))
        which[ok] = k; f1used[ok] = f1
    f = ONEFILT[field].get(band); oc = cb.get("one")
    if f in filts and oc is not None:
        ok = bm["use_" + f].values & (which < 0)
        msyn[ok] = bm["mab_" + f].values[ok] + oc["a0"]; erom[ok] = bm["e_" + f].values[ok]; which[ok] = 9; f1used[ok] = f
    return msyn, which, erom, f1used, cext


def classes(bm, f1used, filts):
    """iso / crowd / neb class of each comparison, from the filter used as f1."""
    n = len(bm); cl = np.array(["none"] * n, dtype=object)
    for f in filts:
        s = f1used == f
        if not s.any(): continue
        c = np.where(bm["neb_" + f].values[s], "neb", np.where(bm["iso_" + f].values[s], "iso", "crowd"))
        cl[s] = c
    return cl


def sigma_lookup(cal, band, which, cl, mag):
    """Scatter (mag) from the calibration table for each comparison; nan where no table exists."""
    out = np.full(len(mag), np.nan)
    tab = cal["bands"].get(band, {}).get("scatter", {})
    for key, t in tab.items():
        w, c = key.split("|"); w = int(w)
        s = (which == w) & (cl == c) & np.isfinite(mag)
        if not s.any(): continue
        b = np.array(t["bins"]); sg = np.array(t["sigma"])
        idx = np.clip(np.searchsorted(b, mag[s], side="right") - 1, 0, len(sg) - 1)
        out[s] = sg[idx]
    return out
