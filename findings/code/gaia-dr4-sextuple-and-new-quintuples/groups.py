"""Find co-moving groups of resolved Gaia DR4 sources (d < 200 pc) and the link statistics PREREG.md asks for.

Output: ~/data/star-multiples/derived/links.parquet (every passing pair) and groups.parquet
(one row per source in a group of >= 2, with group id).
"""
import os, pathlib
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

D = pathlib.Path(os.path.expanduser("~/data/star-multiples"))
OUT = D / "derived"; OUT.mkdir(exist_ok=True)

S_MAX_AU = 50_000.0
# main-sequence M_G -> mass (rough, after Pecaut & Mamajek 2013)
MG_T = np.array([-1.0, 0.5, 1.5, 2.5, 3.5, 4.4, 5.0, 5.8, 6.6, 7.5, 8.5, 9.5, 10.5, 11.5, 12.5, 13.5, 14.5, 16.0, 18.0])
M_T = np.array([4.0, 2.5, 2.0, 1.6, 1.3, 1.05, 0.95, 0.85, 0.75, 0.65, 0.55, 0.45, 0.35, 0.25, 0.18, 0.13, 0.10, 0.08, 0.07])


def mass(mg, bprp):
    m = np.interp(mg, MG_T, M_T)
    wd = (np.nan_to_num(bprp, nan=9) < 1.2) & (mg > 10 + 2.2 * np.nan_to_num(bprp, nan=9))
    m = np.where(wd, 0.6, m)
    return m, wd


def unitvec(ra, dec):
    ra, dec = np.radians(ra), np.radians(dec)
    return np.stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)], 1)


def load():
    s = pd.read_parquet(D / "gaia/src.parquet")
    s = s[np.isfinite(s.pmra) & np.isfinite(s.pmdec)]
    # quality cuts (PREREG change log 2026-12-11 04:40): spurious faint parallaxes in crowded fields
    po = s.parallax / s.parallax_error
    faint_ok = (po > 10) & (s.astrometric_excess_noise.fillna(0) < 1.0)
    l = ((s.l + 180) % 360) - 180
    bulge = (np.abs(l) < 30) & (np.abs(s.b) < 15)
    keep = ((s.phot_g_mean_mag < 19) | faint_ok) & ~(bulge & (s.phot_g_mean_mag > 18))
    # (change log 05:05) photometric sanity: no absolute G fainter than 17.5 (beyond the latest M/early L),
    # no G > 19 within |b| < 10 deg, and a BP-RP colour for every G < 19 source
    mg = s.phot_g_mean_mag + 5 * np.log10(s.parallax / 100.0)
    keep &= (mg < 17.5) & ~((np.abs(s.b) < 10) & (s.phot_g_mean_mag > 19))
    keep &= (s.phot_g_mean_mag >= 19) | np.isfinite(s.bp_rp)
    s = s[keep].reset_index(drop=True)
    mg = s.phot_g_mean_mag + 5 * np.log10(s.parallax / 100.0)
    s["mg"] = mg
    s["mass"], s["wd"] = mass(mg.values, s.bp_rp.values)
    return s


def pairs(s, block=20_000):
    """Angular neighbours within 50,000 AU, filtered block by block with the parallax and
    proper-motion cuts so memory stays small."""
    xyz = unitvec(s.ra.values, s.dec.values)
    tree = cKDTree(xyz)
    plx = s.parallax.values
    theta = np.radians(S_MAX_AU * plx / 1000.0 / 3600.0)
    r = 2 * np.sin(theta / 2)
    Ls = []
    for a in range(0, len(s), block):
        idx = np.arange(a, min(a + block, len(s)))
        nb = tree.query_ball_point(xyz[idx], r[idx], return_sorted=False)
        lens = np.fromiter((len(x) for x in nb), int, len(nb))
        I = np.repeat(idx, lens)
        J = np.fromiter((j for x in nb for j in x), int, lens.sum())
        k = J > I
        if k.any():
            Ls.append(link_stats(s, I[k], J[k]))
        if a % 1_000_000 == 0:
            print("pairs block", a, flush=True)
    return pd.concat(Ls, ignore_index=True)


def link_stats(s, I, J):
    p = s.parallax.values; pe = s.parallax_error.values
    ra = np.radians(s.ra.values); dec = np.radians(s.dec.values)
    cosd = np.sin(dec[I]) * np.sin(dec[J]) + np.cos(dec[I]) * np.cos(dec[J]) * np.cos(ra[I] - ra[J])
    sep_as = np.degrees(np.arccos(np.clip(cosd, -1, 1))) * 3600
    # use the more precise parallax for distance
    pbest = np.where(pe[I] < pe[J], p[I], p[J])
    s_au = sep_as * 1000.0 / pbest
    dplx = np.abs(p[I] - p[J]); sig = np.hypot(pe[I], pe[J])
    depth_pc = np.abs(1000 / p[I] - 1000 / p[J]); s_pc = s_au / 206265.0
    ok_plx = (dplx < 3 * sig) | (depth_pc < 2 * s_pc)
    dmu = np.hypot(s.pmra.values[I] - s.pmra.values[J], s.pmdec.values[I] - s.pmdec.values[J])
    dmu_e = np.sqrt(s.pmra_error.values[I] ** 2 + s.pmra_error.values[J] ** 2 + s.pmdec_error.values[I] ** 2 + s.pmdec_error.values[J] ** 2)
    dv = 4.74 * dmu / pbest; dv_e = 4.74 * dmu_e / pbest
    m = s.mass.values
    v_orb = 29.78 * np.sqrt(np.maximum(2 * (m[I] + m[J]), 0.2) / np.maximum(s_au, 1.0))  # generous mass at pair stage
    ok_v = dv < 1.5 * v_orb + 2 * dv_e
    keep = ok_plx & ok_v & (s_au < S_MAX_AU)
    L = pd.DataFrame(dict(i=I[keep], j=J[keep], sep_as=sep_as[keep], s_au=s_au[keep], dplx=dplx[keep], dplx_sig=(dplx / sig)[keep],
                          dmu=dmu[keep], dv=dv[keep], dv_e=dv_e[keep], v_orb=v_orb[keep]))
    return L


def chance(s, L, r_loc_deg=1.0):
    """R_link: expected number of unrelated sources passing the same cuts within the link's separation,
    from the local density (within r_loc_deg of star i) of sources that pass the parallax/PM cuts
    relative to star i (El-Badry et al. 2021-like density method). Loops over unique i."""
    xyz = unitvec(s.ra.values, s.dec.values)
    tree = cKDTree(xyz)
    r = 2 * np.sin(np.radians(r_loc_deg) / 2)
    p = s.parallax.values; pe = s.parallax_error.values
    pmra = s.pmra.values; pmdec = s.pmdec.values
    R = np.empty(len(L))
    L = L.reset_index(drop=True)
    order = np.argsort(L.i.values, kind="stable")
    Li = L.i.values[order]
    starts = np.flatnonzero(np.r_[True, Li[1:] != Li[:-1]])
    ends = np.r_[starts[1:], len(Li)]
    for n, (a, b) in enumerate(zip(starts, ends)):
        i = Li[a]
        rows = order[a:b]
        ks = np.asarray(tree.query_ball_point(xyz[i], r))
        dp = np.abs(p[ks] - p[i]); dm = np.hypot(pmra[ks] - pmra[i], pmdec[ks] - pmdec[i])
        for row in rows:
            j = L.j.values[row]
            tol_p = max(L.dplx.values[row], 3 * pe[i]); tol_m = max(L.dmu.values[row], 1.0)
            good = (dp <= tol_p) & (dm <= tol_m)
            cnt = good.sum() - 1 - (1 if L.sep_as.values[row] < r_loc_deg * 3600 else 0)  # minus i and j themselves
            R[row] = max(cnt, 0) * (L.sep_as.values[row] / 3600.0) ** 2 / r_loc_deg ** 2
        if n % 200000 == 0:
            print("chance", n, "/", len(starts), flush=True)
    L["R"] = R
    return L


def main():
    s = load()
    print("sources", len(s), flush=True)
    L = pairs(s)
    print("kinematic links", len(L), flush=True)
    n = len(s)
    L = chance(s, L)
    # groups are built from links with R < 1e-2 (candidate or robust, PREREG A.4)
    L = L[L.R < 1e-2].reset_index(drop=True)
    print("links with R<1e-2", len(L), " R<1e-3", int((L.R < 1e-3).sum()), flush=True)
    A = coo_matrix((np.ones(len(L)), (L.i.values, L.j.values)), shape=(n, n))
    ncomp, lab = connected_components(A, directed=False)
    size = np.bincount(lab)
    L["grp"] = lab[L.i.values]
    L["gsize"] = size[L.grp.values]
    L.to_parquet(OUT / "links.parquet")
    ing = np.where(size[lab] >= 2)[0]
    G = s.iloc[ing].copy()
    G["grp"] = lab[ing]; G["gsize"] = size[lab[ing]]; G["row"] = ing
    G.to_parquet(OUT / "groups.parquet")
    print("groups by size:", pd.Series(size[size >= 2]).value_counts().sort_index().to_dict(), flush=True)


if __name__ == "__main__":
    main()
