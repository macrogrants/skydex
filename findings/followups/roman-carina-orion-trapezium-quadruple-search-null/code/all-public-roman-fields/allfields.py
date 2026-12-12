"""Library for the all-fields extension of the blind quartet search (RULES.md, amendment 5).

Sky tiling     : declination bands of 1 deg; each band cut into ceil(360 cos(dec_mid)) equal cells in right ascension.
                 A quartet belongs to the tile that holds its centroid, so nothing is counted twice.
Footprint      : every detector outline of every imaging exposure, laid down from the focal-plane template of
                 31_allfields_index.py, rasterised at 1 arcsec in the tangent plane of the tile; a cell is "inside"
                 if its centre is >= 6.25 arcsec inside an outline (5.5 arcsec rule plus the raster half-diagonal).
Search         : the cut flow of quartets.search(), unchanged, on quartets supplied by a streaming clique enumerator.
                 "std"  : all six separations <= 15 arcsec (as before).
                 "wide" : separations up to the cap R_CAP, pairs linked only if they could belong to a quartet that
                          passes G3 (30,000 AU at the quartet's own parallax distance) and K1; see `wide_pairs`.
Eligible stars : five/six-parameter Gaia DR3 solutions with parallax/error >= 5 (no relaxed-parallax stars).

Inputs : work/trapezium/allfields/exposures.csv, focal_plane_template.json, fields/tiles tables of 32_allfields_footprints.py,
         work/trapezium/allfields/gaia/tile_<i>_<j>.parquet (33_allfields_gaia.py)
Outputs: none (library).   Run: not run directly.
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from quartets import *
from scipy.spatial import cKDTree

AF = os.path.join(W, "allfields")
TILE = 1.0; SUB = 0.25
PAD_STD = 240.0; PAD_WIDE = 990.0           # arcsec of Gaia catalogue kept beyond the footprint
R_CAP = 80.0                                # arcsec: largest separation in the wide mode
MARGIN = 5.5; RES = 1.0
SPEC = ("grism", "prism")
GCOLS = ["source_id", "ra", "dec", "parallax", "parallax_error", "pmra", "pmra_error", "pmdec", "pmdec_error", "parallax_pmra_corr", "parallax_pmdec_corr",
         "pmra_pmdec_corr", "astrometric_params_solved", "ruwe", "phot_g_mean_mag", "bp_rp"]


# ----------------------------------------------------------------------------- tiles
def nra(i):
    return max(1, int(np.ceil(360.0 * np.cos(np.radians(-90.0 + (i + 0.5) * TILE)) / TILE - 1e-9)))


def tile_of(ra, dec):
    ra = np.atleast_1d(np.asarray(ra, float)) % 360.0; dec = np.atleast_1d(np.asarray(dec, float))
    i = np.clip(np.floor((dec + 90.0) / TILE).astype(int), 0, int(180 / TILE) - 1)
    n = np.array([nra(k) for k in range(int(180 / TILE))])[i]
    j = np.minimum(np.floor(ra / (360.0 / n)).astype(int), n - 1)
    return i, j


def tile_box(i, j):
    n = nra(i); w = 360.0 / n
    return dict(i=int(i), j=int(j), ra0=j * w, ra1=(j + 1) * w, dec0=-90.0 + i * TILE, dec1=-90.0 + (i + 1) * TILE, rac=(j + 0.5) * w, decc=-90.0 + (i + 0.5) * TILE, n=n)


def neighbours(i, j):
    """Tiles that touch tile (i, j), itself included."""
    b = tile_box(i, j); out = set()
    for ii in (i - 1, i, i + 1):
        if ii < 0 or ii >= int(180 / TILE): continue
        n = nra(ii); w = 360.0 / n
        j0 = int(np.floor((b["ra0"] - 1e-6) / w)) - 1; j1 = int(np.floor((b["ra1"] + 1e-6) / w)) + 1
        for jj in range(j0, j1 + 1): out.add((ii, jj % n))
    return sorted(out)


# ----------------------------------------------------------------------------- detector outlines
def load_exposures(imaging_only=True):
    e = pd.read_csv(os.path.join(AF, "exposures.csv"))
    if imaging_only:
        e = e[(e.exposure_type == "WFI_IMAGE") & ~e.filt.isin(SPEC) & np.isfinite(e.ra_ref)].reset_index(drop=True)
    return e


def detector_polys(e):
    """(P, 4, 2) array of [ra, dec] corners for every detector of every exposure in e, and the row index of e for each."""
    T = json.load(open(os.path.join(AF, "focal_plane_template.json")))["template"]
    out = []; who = []
    for n, r in enumerate(e.itertuples()):
        t = np.radians(r.roll_ref); c, s = np.cos(t), np.sin(t)
        for d in str(r.dets).split():
            P = np.array(T[r.refdet]["wfi" + d]); X = P[:, 0] * c + P[:, 1] * s; Y = -P[:, 0] * s + P[:, 1] * c
            ra, dec = tan_inverse(X / 3600.0, Y / 3600.0, (r.ra_ref, r.dec_ref))
            out.append(np.c_[ra, dec]); who.append(n)
    return np.array(out), np.array(who)


def dedupe(polys, tol_arcsec=2.0):
    """Drop outlines whose four corners all round to those of an outline already kept (so the union can only shrink)."""
    k = np.round(polys[:, :, 1] * 3600.0 / tol_arcsec).astype(np.int64)
    h = np.round(polys[:, :, 0] * 3600.0 * np.cos(np.radians(polys[:, :, 1])) / tol_arcsec).astype(np.int64)
    key = np.concatenate([h, k], axis=1)
    _, first = np.unique(key, axis=0, return_index=True)
    return np.sort(first)


class TileMask:
    """Raster of the searchable footprint in the tangent plane of one tile."""

    def __init__(self, i, j, polys=None, pad=PAD_STD, path=None):
        self.box = tile_box(i, j); self.tangent = (self.box["rac"], self.box["decc"])
        b = self.box
        cx, cy = local_xy(np.array([b["ra0"], b["ra1"], b["ra0"], b["ra1"]]), np.array([b["dec0"], b["dec0"], b["dec1"], b["dec1"]]), *self.tangent)
        self.half = float(np.ceil(max(np.abs(cx).max(), np.abs(cy).max()) + pad + 30.0)); self.n = int(2 * self.half / RES)
        if path is not None and os.path.exists(path):
            z = np.load(path); assert int(z["n"]) == self.n
            self.m = np.unpackbits(z["bits"])[: self.n * self.n].reshape(self.n, self.n).astype(bool); return
        self.m = np.zeros((self.n, self.n), bool)
        for P in polys:
            X, Y = local_xy(P[:, 0], P[:, 1], *self.tangent)
            ix0 = max(0, int((X.min() + self.half) / RES)); ix1 = min(self.n, int((X.max() + self.half) / RES) + 1)
            iy0 = max(0, int((Y.min() + self.half) / RES)); iy1 = min(self.n, int((Y.max() + self.half) / RES) + 1)
            if ix1 <= ix0 or iy1 <= iy0: continue
            gx = -self.half + (np.arange(ix0, ix1) + 0.5) * RES; gy = -self.half + (np.arange(iy0, iy1) + 0.5) * RES
            ok = np.ones((len(gy), len(gx)), bool); mx, my = X.mean(), Y.mean()
            for a in range(4):
                b_ = (a + 1) % 4; nx, ny = -(Y[b_] - Y[a]), (X[b_] - X[a]); L = np.hypot(nx, ny); nx /= L; ny /= L; c = nx * X[a] + ny * Y[a]
                if nx * mx + ny * my - c < 0: nx, ny, c = -nx, -ny, -c
                ok &= (nx * gx[None, :] + ny * gy[:, None] - c) >= MARGIN + 0.75 * RES
            self.m[iy0:iy1, ix0:ix1] |= ok
        if path is not None:
            np.savez_compressed(path, bits=np.packbits(self.m), n=self.n)

    def contains_xy(self, X, Y):
        X = np.atleast_1d(np.asarray(X, float)); Y = np.atleast_1d(np.asarray(Y, float))
        ix = np.floor((X + self.half) / RES).astype(np.int64); iy = np.floor((Y + self.half) / RES).astype(np.int64)
        ok = (ix >= 0) & (ix < self.n) & (iy >= 0) & (iy < self.n) & np.isfinite(X) & np.isfinite(Y)
        out = np.zeros(X.shape, bool); out[ok] = self.m[iy[ok], ix[ok]]
        return out

    def in_core(self, X, Y):
        ra, dec = tan_inverse(np.asarray(X, float) / 3600.0, np.asarray(Y, float) / 3600.0, self.tangent)
        i, j = tile_of(ra, dec)
        return (i == self.box["i"]) & (j == self.box["j"])

    def core_area_deg2(self, step=5):
        g = -self.half + (np.arange(0, self.n, step) + 0.5) * RES
        GX, GY = np.meshgrid(g, g); sub = self.m[::step, ::step]
        if not sub.any(): return 0.0
        return float((sub & self.in_core(GX, GY).reshape(sub.shape)).sum() * (step * RES) ** 2 / 3600.0 ** 2)


# ----------------------------------------------------------------------------- catalogue
def strict(cat):
    """No relaxed-parallax stars: S2 = five/six-parameter solutions with parallax/error >= 5."""
    cat.relaxed = np.zeros(cat.n, bool); cat.s2 = cat.s1 & (cat.poe >= 5)
    return cat


def load_tile_frame(i, j, field=None, stream=False, gaia_dir=None):
    """Gaia rows of a tile and its neighbours (or of a streamed field tile), before the cut to the mask area."""
    gaia_dir = gaia_dir or os.path.join(AF, "gaia"); fr = []
    if stream:
        fr.append(pd.read_parquet(os.path.join(gaia_dir, "field%d_tile_%d_%d.parquet" % (field, i, j))))
    else:
        for (ii, jj) in neighbours(i, j):
            p = os.path.join(gaia_dir, "tile_%d_%d.parquet" % (ii, jj))
            if os.path.exists(p): fr.append(pd.read_parquet(p))
    return pd.concat(fr, ignore_index=True).drop_duplicates("source_id").reset_index(drop=True)


def cat_from_frame(g, mask, cut=True):
    """Catalogue of a tile from Gaia rows.  cut=False keeps rows outside the mask square (they are never in bounds)."""
    X, Y = local_xy(g.ra.values, g.dec.values, *mask.tangent)
    g = g[(np.abs(X) <= mask.half) & (np.abs(Y) <= mask.half)] if cut else g
    g = g.drop_duplicates("source_id").reset_index(drop=True)
    for c in g.columns:
        if c != "source_id" and g[c].dtype != np.float64 and c not in ("astrometric_params_solved",): g[c] = g[c].astype(np.float64)
    g["parallax_over_error"] = g.parallax / g.parallax_error
    if "bp_rp" not in g: g["bp_rp"] = np.nan
    return strict(Cat(g, tangent=mask.tangent, fp=mask))


def load_tile_cat(i, j, mask, field=None, stream=False, gaia_dir=None):
    return cat_from_frame(load_tile_frame(i, j, field=field, stream=stream, gaia_dir=gaia_dir), mask)


def control(cat, which, seed):
    rng = np.random.default_rng(1000 * {"C2": 2, "C3": 3, "C3W": 4}[which] + seed)
    if which == "C2": c = control_shuffle(cat, rng, mag_bin=0.5, cell_arcsec=300.0)
    elif which == "C3": c = control_scramble(cat, rng)
    else: c = control_scramble(cat, rng, rmin=100.0, rmax=250.0)
    c.tree2 = None; c.i2 = None             # never reuse the eligible-star tree of the catalogue the control was made from
    return strict(c)


# ----------------------------------------------------------------------------- cliques
def std_pairs(cat, idx):
    return cKDTree(np.c_[cat.X[idx], cat.Y[idx]]).query_pairs(RMAX, output_type="ndarray")


def wide_pairs(cat, idx):
    """Pairs (local indices into idx) that can belong to a quartet passing G3 and K1 with d6 <= R_CAP.
    Necessary conditions, each rigorous for stars with parallax/error >= 5 and a quartet chi2 <= CHI2_9:
      the quartet's mean parallax is <= F * (parallax of any member), F = 1 + sqrt(CHI2_9)/5 = 1.931;
      so separation <= max(15", 30" * F * min(parallax_i, parallax_j)) [30,000 AU at 1/mean parallax; 15" for the Carina window];
      and the two-star chi2 (3 dof, covariances summed, velocity floor at its upper bound) is <= the quartet chi2 <= CHI2_9."""
    pr = cKDTree(np.c_[cat.X[idx], cat.Y[idx]]).query_pairs(R_CAP, output_type="ndarray")
    if len(pr) == 0: return pr
    a = idx[pr[:, 0]]; b = idx[pr[:, 1]]
    F = 1.0 + np.sqrt(CHI2_9) / 5.0
    sep = np.hypot(cat.X[a] - cat.X[b], cat.Y[a] - cat.Y[b])
    ok = sep <= np.maximum(RMAX, 30.0 * F * np.minimum(cat.plx[a], cat.plx[b]))
    pr = pr[ok]; a = a[ok]; b = b[ok]
    s = np.maximum(SIGV * F * np.maximum(cat.plx[a], cat.plx[b]) / K, SIGV / (K * D_CARINA_PC / 1000.0))
    C = cat.C[a] + cat.C[b]; C[:, 1, 1] += 2 * s ** 2; C[:, 2, 2] += 2 * s ** 2
    d = cat.x[a] - cat.x[b]
    c2 = np.einsum("ni,nij,nj->n", d, np.linalg.inv(C), d)
    return pr[c2 <= CHI2_9]


def cliques_stream(pairs, n, chunk=200000):
    """Yield (M, 4) arrays of local indices: every 4-clique of the graph given by `pairs` (local indices < n), once."""
    if len(pairs) == 0: return
    lo = np.minimum(pairs[:, 0], pairs[:, 1]); hi = np.maximum(pairs[:, 0], pairs[:, 1])
    o = np.lexsort((hi, lo)); lo = lo[o]; hi = hi[o]
    start = np.searchsorted(lo, np.arange(n + 1))
    deg = np.diff(start); buf = []; nb = 0
    for i in np.flatnonzero(deg >= 3):
        Ni = hi[start[i]:start[i + 1]]; m = len(Ni)
        S = np.zeros((m, m), bool)
        for a in range(m - 1):
            v = hi[start[Ni[a]]:start[Ni[a] + 1]]
            if len(v) == 0: continue
            S[a, np.intersect1d(Ni, v, assume_unique=True, return_indices=True)[1]] = True
        for a in range(m - 2):
            ca = np.flatnonzero(S[a])
            if len(ca) < 2: continue
            k, l = np.nonzero(S[np.ix_(ca, ca)])
            if len(k) == 0: continue
            q = np.empty((len(k), 4), np.int64); q[:, 0] = i; q[:, 1] = Ni[a]; q[:, 2] = Ni[ca[k]]; q[:, 3] = Ni[ca[l]]
            buf.append(q); nb += len(q)
            if nb >= chunk:
                yield np.concatenate(buf); buf = []; nb = 0
    if buf: yield np.concatenate(buf)


KEEP = ["G0_cliques_in_image", "G1_d1>=0.7", "G2_tierP", "G2_tierS", "G2_any_tier", "G3_size", "K1_chi2", "I1_isolated", "FINAL", "I1b_isolated", "FINALb"]


def prefail(cat, Qk, kin_m, kin_Cm, kin_s):
    """True for quartets that certainly fail isolation: one of the 12 eligible (S2) stars nearest the centroid is a
    co-moving neighbour by exactly the test of quartets.isolation() (inside 2.5 R4, not a member, G <= faintest + 1.5,
    chi2 <= CHI2_3).  Such a quartet has N_iso >= 1 and N_iso_b >= 1, so it fails I1 and I1b; skipping the full neighbour
    count for it changes no stage count."""
    if getattr(cat, "tree2", None) is None:
        cat.i2 = np.flatnonzero(cat.s2); cat.tree2 = cKDTree(np.c_[cat.X[cat.i2], cat.Y[cat.i2]])
    px = cat.X[Qk]; py = cat.Y[Qk]; cx = px.mean(1); cy = py.mean(1)
    R4 = np.sqrt(((px - cx[:, None]) ** 2 + (py - cy[:, None]) ** 2).max(1)); gf = np.nanmax(cat.G[Qk], axis=1)
    k = min(12, len(cat.i2)); d, ii = cat.tree2.query(np.c_[cx, cy], k=k)
    if k == 1: d = d[:, None]; ii = ii[:, None]
    ii = np.minimum(ii, len(cat.i2) - 1); cand = cat.i2[ii]
    ok = np.isfinite(d) & (d <= 2.5 * R4[:, None]) & (cat.G[cand] <= gf[:, None] + 1.5)
    for c in range(4): ok &= cand != Qk[:, c][:, None]
    n, c = np.nonzero(ok); out = np.zeros(len(Qk), bool)
    if len(n):
        cc = cand[n, c]; dlt = cat.x[cc] - kin_m[n]; Cv = cat.C[cc] + kin_Cm[n]; s2 = kin_s[n] ** 2
        Cv[:, 1, 1] += s2; Cv[:, 2, 2] += s2
        c2 = np.einsum("ni,nij,nj->n", dlt, np.linalg.inv(Cv), dlt)
        out[np.unique(n[c2 <= CHI2_3])] = True
    return out


def flow(cat, Q, fast=True):
    """The cut flow of quartets.search() for the quartets Q (strict S2, so K1R = K1), with the kinematics computed only
    for quartets that pass the geometric cuts and, if fast, the full neighbour count skipped for quartets that `prefail`
    shows to be non-isolated.  Returns (cut flow, table of K1 quartets that went through the full neighbour count)."""
    cf = dict.fromkeys(KEEP, 0); cf["prefailed_I1"] = 0; cf["G0_cliques_in_image"] = len(Q)
    if len(Q) == 0: return cf, None
    geo = geometry(cat, Q)
    g1 = geo["d1"] >= D1MIN; tP = g1 & (geo["ratio"] <= 3.0); tS = g1 & (geo["ratio"] > 3.0) & (geo["ratio"] <= 4.0) & (geo["r21"] < 2.0); g2 = tP | tS
    cf["G1_d1>=0.7"] = int(g1.sum()); cf["G2_tierP"] = int(tP.sum()); cf["G2_tierS"] = int(tS.sum()); cf["G2_any_tier"] = int(g2.sum())
    Q2 = Q[g2]
    if len(Q2) == 0: return cf, None
    kin = kinematics(cat, Q2); d6 = geo["d6"][g2]
    g3 = np.where(kin["carina"], d6 <= RMAX, d6 * kin["dpc"] <= 30000.0) & np.isfinite(kin["dpc"])
    k1 = g3 & (kin["chi2"] <= CHI2_9)
    cf["G3_size"] = int(g3.sum()); cf["K1_chi2"] = int(k1.sum())
    Qk = Q2[k1]
    if len(Qk) == 0: return cf, None
    if fast:
        pf = prefail(cat, Qk, kin["m"][k1], kin["Cm"][k1], kin["sig_int"][k1]); cf["prefailed_I1"] = int(pf.sum()); Qk = Qk[~pf]
        if len(Qk) == 0: return cf, None
    c, t = search(cat, Q=Qk, return_table=True)
    assert c["K1_chi2"] == len(Qk) and c["K1R_relaxed_ok"] == len(Qk), (c, len(Qk))
    for k in ("I1_isolated", "FINAL", "I1b_isolated", "FINALb"): cf[k] = c[k]
    return cf, t


def run(cat, mask, mode="std", fast=True, sel=None):
    """Cut flow of one tile.  Returns (cut flow, table of K1 quartets that went through the full neighbour count).
    sel: optional boolean array; only quartets made of stars with sel True are formed (the neighbour counts of the
    isolation and chance cuts still use every star).  Used by the cluster scrambles, where only quartets near a moved
    star can differ from the real catalogue."""
    idx = np.flatnonzero(cat.s2 & cat.inb)
    cf = dict.fromkeys(KEEP, 0); cf["prefailed_I1"] = 0; T = []
    if sel is not None: idx = idx[sel[idx]]; cf["n_S2_in_footprint"] = int(len(idx))
    else: cf["n_S2_in_footprint"] = int((cat.s2 & cat.inb & mask.in_core(cat.X, cat.Y)).sum())
    if len(idx) >= 4:
        pairs = std_pairs(cat, idx) if mode == "std" else wide_pairs(cat, idx)
        cf["n_pairs"] = int(len(pairs))
        for q in cliques_stream(pairs, len(idx)):
            Q = idx[q]
            cx = cat.X[Q].mean(1); cy = cat.Y[Q].mean(1)
            Q = Q[mask.contains_xy(cx, cy) & mask.in_core(cx, cy)]
            if len(Q) == 0: continue
            c, t = flow(cat, Q, fast=fast)
            for k in KEEP + ["prefailed_I1"]: cf[k] += c[k]
            if t is not None and len(t): T.append(t)
    T = pd.concat(T, ignore_index=True) if T else pd.DataFrame()
    return cf, T
