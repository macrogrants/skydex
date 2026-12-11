"""Core of the two-epoch proper-motion measurement (rules: work/pm/RULES_preregistered_2026-12-11.txt).
The first-epoch catalogue is normalised to columns:
  fid, ra, dec, mag, star (bool), gal (bool), flux_radius, flagbad (bool), sat (bool), tile (int code), mjd, edgebad (bool)
The Roman master catalogue comes from 03_roman_master.py."""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmlib import *
from scipy.spatial import cKDTree

# ---------------- constants fixed in the rules file ----------------
R_DEF = 1.0        # arcsec, default mutual-nearest-neighbour radius
R_REF = 0.3        # arcsec, reference-galaxy match radius
REF_MAG = (20.0, 24.5)
K_REF, R_TIE, N_REF_MIN = 60, 60.0, 15
R_BLEND = 1.5      # arcsec (R1)
EDGE_PX = 15
S_MIN = 5.0
R_WIDE = 8.0       # arcsec
VETO = [(12, 60.0), (14, 25.0), (16, 10.0), (18, 4.0)]   # Gaia G < x : radius arcsec (R4)
MS_C = np.array([-0.14, 0.12, 0.57, 0.89, 1.02, 1.30, 1.57, 1.97, 2.22, 2.60, 3.30, 4.00])
MS_M = np.array([4.5, 5.4, 6.5, 7.6, 8.5, 10.4, 11.4, 12.6, 13.7, 14.5, 15.6, 17.5])


def ms_absmag(c):
    """solar-metallicity main-sequence M(first-epoch band) against colour c; linear extrapolation at the ends"""
    c = np.asarray(c, float)
    m = np.interp(c, MS_C, MS_M)
    lo = c < MS_C[0]; hi = c > MS_C[-1]
    m = np.where(lo, MS_M[0] + (c - MS_C[0]) * (MS_M[1] - MS_M[0]) / (MS_C[1] - MS_C[0]), m)
    m = np.where(hi, MS_M[-1] + (c - MS_C[-1]) * (MS_M[-1] - MS_M[-2]) / (MS_C[-1] - MS_C[-2]), m)
    return m


def roman_used(M, need_epochs=2):
    """rule 1: objects used as targets"""
    return ((M.nexp >= 2) & (M.nep >= need_epochs) & (M.n == M.nexp) & (M.edge_med >= EDGE_PX)).values


def pointlike_limits(M, gaia_idx):
    """1st-99th percentile of sharpness and FWHM of Gaia stars with proper motions (row indices into M)"""
    s = M.sharp.values[gaia_idx]; f = M.fwhm.values[gaia_idx]
    return np.nanpercentile(s, [1, 99]), np.nanpercentile(f, [1, 99])


def clipped_mean(v, mask, nsig=3.0, iters=4):
    """row-wise sigma-clipped mean of v (n, K) with boolean mask; returns mean, std, count"""
    m = mask.copy()
    for _ in range(iters):
        cnt = m.sum(1)
        mu = np.where(cnt > 0, (v * m).sum(1) / np.maximum(cnt, 1), np.nan)
        var = np.where(cnt > 1, (((v - mu[:, None]) ** 2) * m).sum(1) / np.maximum(cnt - 1, 1), np.nan)
        sd = np.sqrt(var)
        m = mask & (np.abs(v - mu[:, None]) <= nsig * sd[:, None])
    cnt = m.sum(1)
    mu = np.where(cnt > 0, (v * m).sum(1) / np.maximum(cnt, 1), np.nan)
    sd = np.sqrt(np.where(cnt > 1, (((v - mu[:, None]) ** 2) * m).sum(1) / np.maximum(cnt - 1, 1), np.nan))
    return mu, sd, cnt


def measure(M, F, ra0, dec0, t_roman_mjd=None, verbose=True, ref_keep=None, need_epochs=2):
    """Default-channel proper motions. M: Roman master (all objects with nexp>=2 are used for neighbour tests),
    F: first-epoch catalogue (normalised). Returns the matched table (one row per mutual-nearest pair) with displacement,
    local tie, proper motion, and rejection flags that depend only on the two catalogues (R1, R3 partially)."""
    Mr = M[M.nexp >= 2].reset_index(drop=True)
    used = roman_used(Mr, need_epochs)
    fx, fy = tan_project(F.ra.values, F.dec.values, ra0, dec0)
    rt = cKDTree(np.c_[Mr.xi.values, Mr.eta.values]); ft = cKDTree(np.c_[fx, fy])
    # field-median offset from bright-ish unsaturated first-epoch sources
    b = np.where((F.mag.values > 19) & (F.mag.values < 23) & ~F.flagbad.values)[0]
    d, i = rt.query(np.c_[fx[b], fy[b]], distance_upper_bound=0.5)
    ok = np.isfinite(d)
    ox = np.median(Mr.xi.values[i[ok]] - fx[b][ok]); oy = np.median(Mr.eta.values[i[ok]] - fy[b][ok])
    if verbose: print("field-median offset Roman - first epoch (mas): %.1f %.1f from %d" % (1e3 * ox, 1e3 * oy, ok.sum()), flush=True)
    fx = fx + ox; fy = fy + oy
    ft = cKDTree(np.c_[fx, fy])
    # mutual nearest neighbours within R_DEF
    d1, j1 = ft.query(np.c_[Mr.xi.values, Mr.eta.values], distance_upper_bound=R_DEF)      # Roman -> first
    d2, i2 = rt.query(np.c_[fx, fy], distance_upper_bound=R_DEF)                            # first -> Roman
    ri = np.where(np.isfinite(d1))[0]
    mutual = i2[j1[ri]] == ri
    ri = ri[mutual]; fj = j1[ri]
    T = pd.DataFrame(dict(ri=ri, fj=fj))
    T["rid"] = Mr.rid.values[ri]; T["fid"] = F.fid.values[fj]
    T["used"] = used[ri]
    T["dx"] = Mr.xi.values[ri] - fx[fj]; T["dy"] = Mr.eta.values[ri] - fy[fj]
    T["fx"] = fx[fj]; T["fy"] = fy[fj]; T["rx"] = Mr.xi.values[ri]; T["ry"] = Mr.eta.values[ri]
    for c in ["mag", "star", "gal", "flux_radius", "flagbad", "sat", "tile", "mjd", "edgebad"]:
        T[c] = F[c].values[fj]
    T["sep"] = np.hypot(T.dx, T.dy)
    # neighbours (R1): second-nearest in each catalogue
    dd, _ = ft.query(np.c_[fx[fj], fy[fj]], k=2); T["f_nn"] = dd[:, 1]
    dd, _ = rt.query(np.c_[Mr.xi.values[ri], Mr.eta.values[ri]], k=2); T["r_nn"] = dd[:, 1]
    # also: any first-epoch source near the Roman position other than the match, and vice versa
    dd, jj = ft.query(np.c_[Mr.xi.values[ri], Mr.eta.values[ri]], k=2)
    T["f_nn_at_r"] = np.where(jj[:, 0] == fj, dd[:, 1], dd[:, 0])
    dd, jj = rt.query(np.c_[fx[fj], fy[fj]], k=2)
    T["r_nn_at_f"] = np.where(jj[:, 0] == ri, dd[:, 1], dd[:, 0])
    # ---------- reference galaxies ----------
    g = T.gal.values & ~T.flagbad.values & (T.mag.values >= REF_MAG[0]) & (T.mag.values <= REF_MAG[1]) & (T.sep.values <= R_REF) & (Mr.nexp.values[ri] >= 4)
    frmed = np.nanmedian(T.flux_radius.values[g])
    ref = g & (T.flux_radius.values < frmed)
    if ref_keep is not None: ref &= ref_keep(T)
    T["ref"] = ref
    if verbose: print("matched pairs %d, used %d, reference galaxies %d (flux_radius median %.2f)" % (len(T), T.used.sum(), ref.sum(), frmed), flush=True)
    # ---------- local tie, per first-epoch tile ----------
    n = len(T); tx = np.full(n, np.nan); ty = np.full(n, np.nan); tex = np.full(n, np.nan); tey = np.full(n, np.nan); tn = np.zeros(n, int)
    tiles = T.tile.values
    order = np.argsort(tiles, kind="stable"); st = tiles[order]
    bounds = np.r_[0, np.where(np.diff(st) != 0)[0] + 1, n]
    X = np.c_[T.fx.values, T.fy.values]
    for a, b_ in zip(bounds[:-1], bounds[1:]):
        idx = order[a:b_]; rr = idx[ref[idx]]
        if len(rr) < N_REF_MIN: continue
        k = min(K_REF + 1, len(rr))
        dd, jj = cKDTree(X[rr]).query(X[idx], k=k, distance_upper_bound=R_TIE)
        valid = np.isfinite(dd) & (dd > 1e-6)          # excludes the target itself when it is a reference
        jj = np.where(valid, jj, 0)
        vx = T.dx.values[rr][jj]; vy = T.dy.values[rr][jj]
        # keep at most K_REF
        rank = np.cumsum(valid, 1); valid &= rank <= K_REF
        mx, sx, cx = clipped_mean(vx, valid); my, sy, cy = clipped_mean(vy, valid)
        good = np.minimum(cx, cy) >= N_REF_MIN
        tx[idx] = np.where(good, mx, np.nan); ty[idx] = np.where(good, my, np.nan)
        tex[idx] = sx / np.sqrt(np.maximum(cx, 1)); tey[idx] = sy / np.sqrt(np.maximum(cy, 1)); tn[idx] = np.minimum(cx, cy)
    T["tie_x"] = tx; T["tie_y"] = ty; T["tie_ex"] = tex; T["tie_ey"] = tey; T["tie_n"] = tn
    T["ddx"] = T.dx - T.tie_x; T["ddy"] = T.dy - T.tie_y           # displacement relative to galaxies (arcsec)
    tr = Mr.mjd.values[ri] if t_roman_mjd is None else t_roman_mjd
    T["base_yr"] = (tr - T.mjd.values) / 365.25
    T["pmx"] = 1e3 * T.ddx / T.base_yr; T["pmy"] = 1e3 * T.ddy / T.base_yr      # mas/yr (x = RA*cos(dec) east, y = Dec north)
    T["disp"] = np.hypot(T.ddx, T.ddy)
    return T, Mr, (ox, oy)


def noise_model(T, bins=None):
    """per-axis MAD scatter of the leave-one-out displacement of the reference galaxies against first-epoch magnitude"""
    if bins is None: bins = np.arange(REF_MAG[0], REF_MAG[1] + 0.01, 0.5)
    # amendment A4: beyond the reference range use compact galaxies that are too faint to be references
    frmed = np.nanmedian(T.flux_radius.values[T.gal.values & ~T.flagbad.values & (T.mag.values >= REF_MAG[0]) & (T.mag.values <= REF_MAG[1]) & (T.sep.values <= R_REF)])
    faint = T.gal & ~T.flagbad & (T.mag > REF_MAG[1]) & (T.mag <= 26.5) & (T.sep <= R_REF) & (T.flux_radius < frmed)
    r = T[(T.ref | faint) & T.used & np.isfinite(T.ddx)]
    bins = np.r_[bins, np.arange(REF_MAG[1] + 0.5, 26.51, 0.5)]
    rows = []
    for lo, hi in zip(bins[:-1], bins[1:]):
        m = (r.mag >= lo) & (r.mag < hi)
        if m.sum() < 30: continue
        rows.append(dict(mag=0.5 * (lo + hi), n=int(m.sum()), sx=mad_sigma(r.ddx[m]), sy=mad_sigma(r.ddy[m]),
                         medx=np.median(r.ddx[m]), medy=np.median(r.ddy[m])))
    N = pd.DataFrame(rows); N["s1d"] = np.sqrt(0.5 * (N.sx ** 2 + N.sy ** 2))
    return N


def significance(T, N):
    s = np.interp(T.mag.values, N.mag.values, N.s1d.values)       # flat extrapolation outside the reference range
    te = np.sqrt(0.5 * (T.tie_ex.values ** 2 + T.tie_ey.values ** 2))
    rom = T.rom_sig.values if "rom_sig" in T else 0.0          # amendment A5
    T["sig_gal"] = s; T["sig_tie"] = te
    T["sig1d"] = np.sqrt(s ** 2 + te ** 2 + rom ** 2)
    T["S"] = T.disp / T.sig1d
    T["pm"] = np.hypot(T.pmx, T.pmy)
    T["pm_err"] = 1e3 * T.sig1d / T.base_yr
    return T


def gaia_veto(x, y, gx, gy, gmag, self_r=0.5):
    """R4: within the veto radius of a bright Gaia star (the star itself, within self_r, excepted)"""
    bad = np.zeros(len(x), bool)
    lo = -99
    P = np.c_[x, y]
    for gmax, rad in VETO:
        m = (gmag >= lo) & (gmag < gmax)
        lo = gmax
        if m.sum() == 0: continue
        t = cKDTree(np.c_[gx[m], gy[m]])
        nb = t.query_ball_point(P, rad)
        for k, l in enumerate(nb):
            if not l: continue
            dd = np.hypot(gx[m][l] - x[k], gy[m][l] - y[k])
            if (dd > self_r).any(): bad[k] = True
    return bad
