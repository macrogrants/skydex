"""Core of the Trapezium quadruple search: catalogue container, clique enumeration, geometric, kinematic,
isolation and false-alarm tests exactly as fixed in work/trapezium/RULES.md.  The same functions are used for
the real data, the three controls, the injections and the Track 1 (catalogued) systems.

Inputs : work/trapezium/gaia_all.parquet, deliverables/roman_release_wcs.json, work/trapezium/coverage_mask.npz
Outputs: none (library)
Run    : not run directly (see 05_search.py, 06_controls.py, 07_injections.py, 09_track1.py).
"""
import os, sys, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tlib import *
import pandas as pd
from scipy.spatial import cKDTree
from scipy.stats import chi2 as chi2dist

RMAX = 15.0
D1MIN = 0.7
CHI2_9 = float(chi2dist.isf(0.01, 9))      # 21.666
CHI2_PM6 = float(chi2dist.isf(0.20, 6))    # 8.558
CHI2_3 = float(chi2dist.isf(0.01, 3))      # 11.345
PLX_CARINA = (0.35, 0.50)
SIGV = 2.0
PAIRS = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]
ASTRO_COLS = ["parallax", "parallax_error", "parallax_over_error", "pmra", "pmra_error", "pmdec", "pmdec_error",
              "parallax_pmra_corr", "parallax_pmdec_corr", "pmra_pmdec_corr", "astrometric_params_solved", "ruwe"]


class Cat:
    """Arrays for all S0 stars.  X, Y: tangent-plane arcsec (east, north) about the image CRVAL at epoch 2016.0."""

    def __init__(self, df, wcs=None, mask=None, tangent=None, fp=None):
        """tangent=(ra, dec): build a catalogue for a field that is not in the release image (no pixel coordinates,
        every star counted as in bounds); otherwise the release-image WCS and coverage mask are used."""
        self.noimage = tangent is not None
        self.fp = fp
        if self.noimage:
            self.wcs = ImageWCS(tangent, [0.0, 0.0], [[-0.11 / 3600, 0], [0, 0.11 / 3600]]); self.mask = None
        else:
            self.wcs = wcs if wcs is not None else load_wcs()
            self.mask = mask if mask is not None else load_mask()
        self.df = df.reset_index(drop=True)
        d = self.df
        self.n = len(d)
        self.sid = d.source_id.values
        self.G = d.phot_g_mean_mag.values.astype(float)
        X, Y = local_xy(d.ra.values, d.dec.values, self.wcs.crval[0], self.wcs.crval[1])
        self.X = X; self.Y = Y
        self.set_astro(d)

    def set_astro(self, d):
        g = lambda c: d[c].values.astype(float)
        self.plx, self.eplx, self.poe = g("parallax"), g("parallax_error"), g("parallax_over_error")
        self.pmra, self.epmra, self.pmdec, self.epmdec = g("pmra"), g("pmra_error"), g("pmdec"), g("pmdec_error")
        self.c12, self.c13, self.c23 = g("parallax_pmra_corr"), g("parallax_pmdec_corr"), g("pmra_pmdec_corr")
        self.aps = d["astrometric_params_solved"].values
        self.ruwe = g("ruwe")
        self.finish()

    def finish(self):
        self.s1 = np.isin(self.aps, (31, 95)) & np.isfinite(self.plx) & np.isfinite(self.pmra) & np.isfinite(self.pmdec)
        std = self.s1 & (self.poe >= 5)
        self.relaxed = self.s1 & (self.G > 16.5) & (self.poe >= 3.5) & (self.poe < 5)
        self.s2 = std | self.relaxed
        # observed vector and covariance (Gaia formal)
        self.x = np.stack([self.plx, self.pmra, self.pmdec], axis=1)
        C = np.zeros((self.n, 3, 3))
        C[:, 0, 0] = self.eplx ** 2; C[:, 1, 1] = self.epmra ** 2; C[:, 2, 2] = self.epmdec ** 2
        C[:, 0, 1] = C[:, 1, 0] = self.c12 * self.eplx * self.epmra
        C[:, 0, 2] = C[:, 2, 0] = self.c13 * self.eplx * self.epmdec
        C[:, 1, 2] = C[:, 2, 1] = self.c23 * self.epmra * self.epmdec
        self.C = C
        # pixel coordinates in the release image at epoch 2026.81
        dt = EPOCH_IMG - EPOCH_GAIA
        Xe = self.X + np.nan_to_num(self.pmra) * dt / 1000.0
        Ye = self.Y + np.nan_to_num(self.pmdec) * dt / 1000.0
        self.xpix, self.ypix = xy_to_pix(self.wcs, Xe, Ye)
        self.inb = (self.xpix >= 50) & (self.xpix <= NX - 51) & (self.ypix >= 50) & (self.ypix <= NY - 51)
        if getattr(self, "noimage", False):
            fp = getattr(self, "fp", None)
            self.inb = fp.contains_xy(Xe, Ye) if fp is not None else np.ones(self.n, bool)
        self.tree1 = None; self.tree0 = None

    def trees(self):
        if self.tree1 is None:
            self.i1 = np.flatnonzero(self.s1)
            self.tree1 = cKDTree(np.c_[self.X[self.i1], self.Y[self.i1]])
            self.i0 = np.flatnonzero(~self.s1)
            self.tree0 = cKDTree(np.c_[self.X[self.i0], self.Y[self.i0]]) if len(self.i0) else None
            self.treeall = cKDTree(np.c_[self.X, self.Y])


class Footprint:
    """Union of convex detector quadrilaterals (L2 s_region polygons) in the tangent plane of a field.
    contains_xy is True where a point is inside at least `nmin` polygons with >= margin arcsec to every edge."""

    def __init__(self, polys_radec, tangent, margin_arcsec=5.5, nmin=1):
        self.tangent = tangent; self.margin = margin_arcsec; self.nmin = nmin
        H = []
        for P in polys_radec:
            X, Y = local_xy(P[:, 0], P[:, 1], tangent[0], tangent[1])
            cx, cy = X.mean(), Y.mean()
            hp = []
            for a in range(len(X)):
                b = (a + 1) % len(X)
                nx, ny = -(Y[b] - Y[a]), (X[b] - X[a])
                L = np.hypot(nx, ny); nx /= L; ny /= L
                c = nx * X[a] + ny * Y[a]
                if nx * cx + ny * cy - c < 0: nx, ny, c = -nx, -ny, -c
                hp.append((nx, ny, c))
            H.append(hp)
        self.H = np.array(H)                       # (npoly, 4, 3)
        self.cen = np.array([[np.mean(local_xy(P[:, 0], P[:, 1], tangent[0], tangent[1])[0]), np.mean(local_xy(P[:, 0], P[:, 1], tangent[0], tangent[1])[1])] for P in polys_radec])

    def count_xy(self, X, Y):
        X = np.atleast_1d(np.asarray(X, float)); Y = np.atleast_1d(np.asarray(Y, float))
        n = np.zeros(X.shape, int)
        for hp, c in zip(self.H, self.cen):
            near = (np.abs(X - c[0]) < 400) & (np.abs(Y - c[1]) < 400)
            if not near.any(): continue
            ok = np.ones(near.sum(), bool)
            for nx, ny, cc in hp:
                ok &= (nx * X[near] + ny * Y[near] - cc) >= self.margin
            n[near] += ok
        return n

    def contains_xy(self, X, Y):
        return self.count_xy(X, Y) >= self.nmin


def xy_to_pix(wcs, X, Y):
    """Tangent-plane arcsec about wcs.crval -> array pixel coordinates."""
    xi = np.asarray(X) / 3600.0; eta = np.asarray(Y) / 3600.0
    u = wcs.cdi[0, 0] * xi + wcs.cdi[0, 1] * eta
    v = wcs.cdi[1, 0] * xi + wcs.cdi[1, 1] * eta
    if wcs.poly:
        du, dv = wcs._poly(u, v)
        u = u + du; v = v + dv
    return u + wcs.crpix[0], v + wcs.crpix[1]


def load_mask():
    z = np.load(os.path.join(W, "coverage_mask.npz"))
    return dict(blank=z["blank"], block=int(z["block"]))


def is_blank(mask, x, y):
    if mask is None:
        return np.zeros(np.shape(x), bool)
    b = mask["block"]; a = mask["blank"]
    i = np.clip((np.asarray(y) // b).astype(int), 0, a.shape[0] - 1)
    j = np.clip((np.asarray(x) // b).astype(int), 0, a.shape[1] - 1)
    return a[i, j]


def load_gaia():
    return pd.read_parquet(os.path.join(W, "gaia_all.parquet"))


# ----------------------------------------------------------------------------- enumeration
def enumerate_cliques(X, Y, idx, rmax=RMAX):
    """All 4-subsets of the stars `idx` with all six separations <= rmax.  Returns (N,4) array of global indices."""
    pts = np.c_[X[idx], Y[idx]]
    tree = cKDTree(pts)
    pr = tree.query_pairs(rmax, output_type="ndarray")
    n = len(idx)
    nb = [[] for _ in range(n)]
    for a, b in pr:
        if a < b: nb[a].append(b)
        else: nb[b].append(a)
    nbset = [set(v) for v in nb]
    out = []
    for i in range(n):
        Ni = nb[i]
        if len(Ni) < 3: continue
        Ni = sorted(Ni)
        for j in Ni:
            sj = nbset[j]
            Cij = [k for k in Ni if k > j and k in sj]
            for a, k in enumerate(Cij):
                sk = nbset[k]
                for l in Cij[a + 1:]:
                    if l in sk: out.append((i, j, k, l))
    if not out:
        return np.zeros((0, 4), int)
    return idx[np.asarray(out, int)]


# ----------------------------------------------------------------------------- geometry
_T = np.array([1 + 0j, -0.5 + 1j * np.sqrt(3) / 2, -0.5 - 1j * np.sqrt(3) / 2, 0j])
_T = _T / np.sqrt(np.mean(np.abs(_T) ** 2))
_PERMS = np.array(list(itertools.permutations(range(4))))


def procrustes_rms(px, py):
    """Full Procrustes RMS residual of 4 points (N,4) against the centred equilateral triangle (see RULES.md)."""
    z = (px - px.mean(1, keepdims=True)) + 1j * (py - py.mean(1, keepdims=True))
    z = z / np.sqrt(np.mean(np.abs(z) ** 2, axis=1, keepdims=True))
    best = np.full(z.shape[0], np.inf)
    for zz in (z, np.conj(z)):
        zp = zz[:, _PERMS]                                    # (N,24,4)
        s = np.abs(np.sum(np.conj(zp) * _T[None, None, :], axis=2))   # (N,24)
        res = 1.0 - (s / 4.0) ** 2                            # mean squared residual after optimal rotation+scale
        best = np.minimum(best, res.min(1))
    return np.sqrt(np.clip(best, 0, None))


def hull_is_triangle(px, py):
    """True where one of the four points lies inside the triangle of the other three."""
    def cross(ax, ay, bx, by, cx, cy):
        return (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
    res = np.zeros(px.shape[0], bool)
    for p in range(4):
        o = [q for q in range(4) if q != p]
        a, b, c = o
        d1 = cross(px[:, a], py[:, a], px[:, b], py[:, b], px[:, p], py[:, p])
        d2 = cross(px[:, b], py[:, b], px[:, c], py[:, c], px[:, p], py[:, p])
        d3 = cross(px[:, c], py[:, c], px[:, a], py[:, a], px[:, p], py[:, p])
        res |= ((d1 > 0) & (d2 > 0) & (d3 > 0)) | ((d1 < 0) & (d2 < 0) & (d3 < 0))
    return res


def geometry(cat, Q):
    px = cat.X[Q]; py = cat.Y[Q]
    d = np.stack([np.hypot(px[:, a] - px[:, b], py[:, a] - py[:, b]) for a, b in PAIRS], axis=1)
    ds = np.sort(d, axis=1)
    out = dict(d1=ds[:, 0], d2=ds[:, 1], d6=ds[:, 5])
    with np.errstate(divide="ignore", invalid="ignore"):
        out["ratio"] = ds[:, 5] / ds[:, 0]
        out["r21"] = ds[:, 1] / ds[:, 0]
    cx = px.mean(1); cy = py.mean(1)
    out["cx"] = cx; out["cy"] = cy
    out["R4"] = np.sqrt(((px - cx[:, None]) ** 2 + (py - cy[:, None]) ** 2).max(1))
    return out


# ----------------------------------------------------------------------------- kinematics
def kinematics(cat, Q):
    """GLS mean and chi2 for each quartet (rows of Q)."""
    x = cat.x[Q]                                   # (N,4,3)
    C = cat.C[Q].copy()                            # (N,4,3,3)
    w = 1.0 / cat.eplx[Q] ** 2
    pbar = (w * cat.plx[Q]).sum(1) / w.sum(1)
    carina = (pbar >= PLX_CARINA[0]) & (pbar <= PLX_CARINA[1])
    with np.errstate(divide="ignore", invalid="ignore"):
        dpc = np.where(carina, D_CARINA_PC, 1000.0 / pbar)
    dpc = np.where(pbar > 0, dpc, np.nan)
    s = SIGV / (K * dpc / 1000.0)                  # mas/yr
    C[:, :, 1, 1] += (s ** 2)[:, None]; C[:, :, 2, 2] += (s ** 2)[:, None]
    Wi = np.linalg.inv(C)
    A = Wi.sum(1)
    b = np.einsum("nkij,nkj->ni", Wi, x)
    Cm = np.linalg.inv(A)
    m = np.einsum("nij,nj->ni", Cm, b)
    r = x - m[:, None, :]
    chi2 = np.einsum("nki,nkij,nkj->n", r, Wi, r)
    # proper-motion-only test (marginal 2x2 blocks)
    C2 = C[:, :, 1:, 1:]; W2 = np.linalg.inv(C2); A2 = W2.sum(1)
    m2 = np.einsum("nij,nj->ni", np.linalg.inv(A2), np.einsum("nkij,nkj->ni", W2, x[:, :, 1:]))
    r2 = x[:, :, 1:] - m2[:, None, :]
    chi2pm = np.einsum("nki,nkij,nkj->n", r2, W2, r2)
    # parallax-only chi2 (3 dof), for information
    chi2plx = (w * (cat.plx[Q] - pbar[:, None]) ** 2).sum(1)
    return dict(pbar=pbar, carina=carina, dpc=dpc, sig_int=s, m=m, Cm=Cm, chi2=chi2, chi2pm=chi2pm, chi2plx=chi2plx,
                nrelaxed=cat.relaxed[Q].sum(1))


# ----------------------------------------------------------------------------- isolation / false alarm
def isolation(cat, Q, geo, kin, rows):
    """For the quartets `rows` (indices into Q) count co-moving neighbours.  Returns dict of arrays aligned with rows."""
    cat.trees()
    keys = ["N_iso", "N_ann", "N_iso_b", "N_ann_b", "N_2p", "N_any", "Gfaint"]
    out = {k: np.zeros(len(rows), int) for k in keys}
    out["Gfaint"] = np.zeros(len(rows))
    for t, q in enumerate(rows):
        mem = Q[q]
        cx, cy, R4 = geo["cx"][q], geo["cy"][q], geo["R4"][q]
        gf = np.nanmax(cat.G[mem]); out["Gfaint"][t] = gf
        cand = cat.i1[cat.tree1.query_ball_point([cx, cy], 12 * R4)]
        cand = cand[~np.isin(cand, mem)]
        cand = cand[cat.G[cand] <= gf + 1.5]
        if len(cand):
            dlt = cat.x[cand] - kin["m"][q]
            Cv = cat.C[cand] + kin["Cm"][q][None]
            s2 = kin["sig_int"][q] ** 2
            Cv[:, 1, 1] += s2; Cv[:, 2, 2] += s2
            c2 = np.einsum("ni,nij,nj->n", dlt, np.linalg.inv(Cv), dlt)
            com = c2 <= CHI2_3
            r = np.hypot(cat.X[cand] - cx, cat.Y[cand] - cy)
            inn = r <= 2.5 * R4; ann = (r >= 3 * R4) & (r <= 12 * R4)
            q2 = cat.s2[cand]
            out["N_iso"][t] = np.sum(com & inn); out["N_ann"][t] = np.sum(com & ann)
            out["N_iso_b"][t] = np.sum(com & inn & q2); out["N_ann_b"][t] = np.sum(com & ann & q2)
        if cat.tree0 is not None:
            c0 = cat.i0[cat.tree0.query_ball_point([cx, cy], 2.5 * R4)]
            out["N_2p"][t] = np.sum(cat.G[c0] <= gf + 1.5)
        out["N_any"][t] = len(cat.treeall.query_ball_point([cx, cy], 2.5 * R4)) - 4
    for sfx in ("", "_b"):
        lam = (out["N_ann" + sfx] + 1) / 135.0
        out["lam" + sfx] = lam
        out["P3" + sfx] = 1 - np.exp(-lam) * (1 + lam + lam ** 2 / 2)
        out["P4" + sfx] = 1 - np.exp(-lam) * (1 + lam + lam ** 2 / 2 + lam ** 3 / 6)
    return out


# ----------------------------------------------------------------------------- full pipeline
STAGES = ["G0_cliques_in_image", "G1_d1>=0.7", "G2_tierP", "G2_tierS", "G2_any_tier", "G3_size", "K1_chi2", "K1R_relaxed_ok",
          "I1_isolated", "F1_Pfalse", "FINAL", "FINAL_tierP", "FINAL_groups",
          "I1b_isolated", "F1b_Pfalse", "FINALb", "FINALb_groups"]


def n_groups(Q):
    """Number of connected groups among quartets sharing stars."""
    if len(Q) == 0: return 0
    parent = {}
    def find(a):
        while parent.setdefault(a, a) != a:
            parent[a] = parent[parent[a]]; a = parent[a]
        return a
    for q in Q:
        r0 = find(q[0])
        for s in q[1:]:
            parent[find(s)] = r0
    return len({find(q[0]) for q in Q})


def search(cat, Q=None, return_table=False, keep="K1"):
    """Run the whole cut flow.  If Q is None, enumerate cliques among in-image S2 stars.
    Returns (cutflow dict, DataFrame of quartets that pass K1 (+K1R) with all measurements)."""
    cf = dict.fromkeys(STAGES, 0)
    if Q is None:
        idx = np.flatnonzero(cat.s2 & cat.inb)
        Q = enumerate_cliques(cat.X, cat.Y, idx)
        if len(Q):
            geo = geometry(cat, Q)
            dt = EPOCH_IMG - EPOCH_GAIA
            cxp, cyp = xy_to_pix(cat.wcs, geo["cx"], geo["cy"])
            ok = ~is_blank(cat.mask, cxp, cyp)
            if getattr(cat, "fp", None) is not None:
                ok &= cat.fp.contains_xy(geo["cx"], geo["cy"])
            Q = Q[ok]
    cf["G0_cliques_in_image"] = len(Q)
    if len(Q) == 0:
        return cf, pd.DataFrame()
    geo = geometry(cat, Q)
    g1 = geo["d1"] >= D1MIN
    tP = g1 & (geo["ratio"] <= 3.0)
    tS = g1 & (geo["ratio"] > 3.0) & (geo["ratio"] <= 4.0) & (geo["r21"] < 2.0)
    g2 = tP | tS
    kin = kinematics(cat, Q)
    # G3: Carina-consistent quartets d6 <= 15"; all others projected d6 <= 30,000 AU at 1/mean parallax
    g3 = g2 & np.where(kin["carina"], geo["d6"] <= RMAX, geo["d6"] * kin["dpc"] <= 30000.0) & np.isfinite(kin["dpc"])
    k1 = g3 & (kin["chi2"] <= CHI2_9)
    k1r = k1 & ((kin["nrelaxed"] == 0) | (kin["carina"] & (kin["chi2pm"] <= CHI2_PM6)))
    cf["G1_d1>=0.7"] = int(g1.sum()); cf["G2_tierP"] = int(tP.sum()); cf["G2_tierS"] = int(tS.sum())
    cf["G2_any_tier"] = int(g2.sum()); cf["G3_size"] = int(g3.sum()); cf["K1_chi2"] = int(k1.sum()); cf["K1R_relaxed_ok"] = int(k1r.sum())
    rows = np.flatnonzero(k1r if keep == "K1" else (g3 if keep == "G3" else np.ones(len(Q), bool)))
    iso = isolation(cat, Q, geo, kin, rows)
    passk = k1r[rows]
    i1 = passk & (iso["N_iso"] == 0); f1 = i1 & (iso["P3"] < 1e-3)
    i1b = passk & (iso["N_iso_b"] == 0); f1b = i1b & (iso["P3_b"] < 1e-3)
    cf["I1_isolated"] = int(i1.sum()); cf["F1_Pfalse"] = int(f1.sum()); cf["FINAL"] = int(f1.sum())
    cf["FINAL_tierP"] = int((f1 & tP[rows]).sum()); cf["FINAL_groups"] = n_groups(Q[rows][f1])
    cf["I1b_isolated"] = int(i1b.sum()); cf["F1b_Pfalse"] = int(f1b.sum()); cf["FINALb"] = int(f1b.sum())
    cf["FINALb_groups"] = n_groups(Q[rows][f1b])
    if not return_table:
        return cf, None
    T = pd.DataFrame(dict(i0=Q[rows, 0], i1=Q[rows, 1], i2=Q[rows, 2], i3=Q[rows, 3]))
    for c in range(4):
        T["sid%d" % c] = cat.sid[Q[rows, c]]
    for k in ("d1", "d2", "d6", "ratio", "r21", "cx", "cy", "R4"):
        T[k] = geo[k][rows]
    T["tier"] = np.where(tP[rows], "P", np.where(tS[rows], "S", "-"))
    T["hull_triangle"] = hull_is_triangle(cat.X[Q[rows]], cat.Y[Q[rows]])
    T["procrustes"] = procrustes_rms(cat.X[Q[rows]], cat.Y[Q[rows]])
    for k in ("pbar", "carina", "dpc", "sig_int", "chi2", "chi2pm", "chi2plx", "nrelaxed"):
        T[k] = kin[k][rows]
    T["mean_plx"] = kin["m"][rows, 0]; T["mean_pmra"] = kin["m"][rows, 1]; T["mean_pmdec"] = kin["m"][rows, 2]
    T["e_mean_plx"] = np.sqrt(kin["Cm"][rows, 0, 0]); T["e_mean_pmra"] = np.sqrt(kin["Cm"][rows, 1, 1]); T["e_mean_pmdec"] = np.sqrt(kin["Cm"][rows, 2, 2])
    T["p_chi2"] = chi2dist.sf(T.chi2, 9); T["p_chi2pm"] = chi2dist.sf(T.chi2pm, 6)
    for k, v in iso.items():
        T[k] = v
    T["all_s1"] = cat.s1[Q[rows]].all(1); T["all_s2"] = cat.s2[Q[rows]].all(1); T["all_inb"] = cat.inb[Q[rows]].all(1)
    cxp, cyp = xy_to_pix(cat.wcs, geo["cx"][rows], geo["cy"][rows])
    T["centroid_blank"] = is_blank(cat.mask, cxp, cyp)
    T["pass_G1"] = g1[rows]; T["pass_G2"] = g2[rows]; T["pass_G3"] = g3[rows]; T["pass_K1only"] = k1[rows]
    T["pass_K1"] = k1r[rows]; T["pass_I1"] = i1; T["pass_F1"] = f1; T["pass_I1b"] = i1b; T["pass_F1b"] = f1b
    T["Gbright"] = np.nanmin(cat.G[Q[rows]], axis=1)
    T["max_ruwe"] = np.nanmax(cat.ruwe[Q[rows]], axis=1)
    T["min_poe"] = np.nanmin(cat.poe[Q[rows]], axis=1)
    return cf, T


# ----------------------------------------------------------------------------- controls
def control_shuffle(cat, rng, mag_bin=0.25, cell_arcsec=None):
    """C1 (cell_arcsec None) / C2: permute the astrometric record among S1 stars in G bins (and spatial cells)."""
    d = cat.df
    i1 = np.flatnonzero(cat.s1)
    key = np.floor(np.nan_to_num(cat.G[i1], nan=99.0) / mag_bin).astype(np.int64)
    if cell_arcsec:
        cxk = np.floor(cat.X[i1] / cell_arcsec).astype(np.int64); cyk = np.floor(cat.Y[i1] / cell_arcsec).astype(np.int64)
        key = key + 1000 * (cxk - cxk.min()) + 1000000 * (cyk - cyk.min())
    r = rng.random(len(i1))
    order = np.lexsort((r, key))                     # random order inside each key group
    ks = key[order]
    src = np.empty(len(i1), int)
    # within each group apply a cyclic-free random permutation: targets sorted by key, sources shuffled again
    r2 = rng.random(len(i1)); order2 = np.lexsort((r2, key))
    src[order] = order2                               # star order[n] receives the record of star order2[n] (same key)
    perm = np.arange(cat.n); perm[i1] = i1[src]
    new = Cat.__new__(Cat)
    new.__dict__.update(cat.__dict__)
    for a in ("plx", "eplx", "poe", "pmra", "epmra", "pmdec", "epmdec", "c12", "c13", "c23", "aps", "ruwe"):
        setattr(new, a, getattr(cat, a)[perm])
    new.finish()
    return new


def control_scramble(cat, rng, rmin=20.0, rmax=60.0):
    """C3: displace every star by a random vector (uniform in area in the annulus rmin..rmax arcsec)."""
    new = Cat.__new__(Cat)
    new.__dict__.update(cat.__dict__)
    r = np.sqrt(rng.uniform(rmin ** 2, rmax ** 2, cat.n)); th = rng.uniform(0, 2 * np.pi, cat.n)
    new.X = cat.X + r * np.cos(th); new.Y = cat.Y + r * np.sin(th)
    new.finish()
    return new
