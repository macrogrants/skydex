"""Group A, second statistic (see shortlist.md, amendment of 2026-12-12 between 05:12 and 05:17 UTC): Hodge's LMC dark nebulae against the colour
of ALL stars just below the red clump in the Roman eight-band table (work/lmcvar/colors.parquet, program 1006; read-only).

  population : S/N > 20 in F062 and F158; 18.9 < F158 - 0.29 (C - 0.5) < 20.5; C = F062 - F158
  patch      : circle r = max(15", sqrt(a b)/2); annulus 2r..4r (outer radius clipped to 60..240")
  excess     : median C (patch) - median C (annulus); scan +/-120" in 15" steps (half the patch radius for patches above 30"), keep the maximum (patch needs >= 40 stars)
  controls   : 200 random centres (reduced from 300 and binned in radius to keep the run to minutes; departures from the written plan) >= 6' from every listed cloud, same scan
  second     : the same excess in C2 = F087 - F184 at the position of the maximum
  counts     : [N(F062 < 21.5) / N(F158 < 20.0)] patch over annulus
Rows of Hodge 1972 (PASP 84, 365) Table I and Hodge 1988 (PASP 100, 346) Table II as printed (positions 1975), checked against the page images.

Output: work/oldpapers/hodge/{allstar_clouds.csv, allstar_controls.csv, allstar_summary.txt, allstar_map_<id>.png, field_colour_map.png}
"""
import os, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oplib as o
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = os.path.join(o.W, "hodge"); os.makedirs(OUT, exist_ok=True)
PC_PER_ARCMIN = 10 ** ((18.4 + 5) / 5.0) * np.radians(1 / 60.0)
# id, paper, No., RA h, RA min, Dec deg, Dec arcmin (1975), a, b (arcmin for H72, parsec for H88), Lynds class / opacity, H72 density
CLOUDS = [("A1", "H88", 36, 5, 19.1, -69, 31, 7, 7, "4", ""), ("A2", "H88", 38, 5, 19.3, -69, 38, 12, 7, "3-5", ""), ("A3", "H88", 40, 5, 19.5, -69, 39, 17, 5, "4", ""),
          ("A4", "H88", 29, 5, 18.0, -69, 33, 10, 7, "3", ""), ("A5", "H88", 33, 5, 18.5, -69, 34, 14, 7, "", ""), ("A6", "H88", 37, 5, 19.2, -69, 34, 24, 24, "1", ""),
          ("A7", "H88", 39, 5, 19.3, -69, 27, 24, 10, "1", ""), ("A8", "H88", 44, 5, 21.6, -69, 19, 26, 12, "2", ""),
          ("A9", "H72", 21, 5, 22.0, -69, 48, 1.5, 1.5, "3", "0.4"), ("A10", "H72", 24, 5, 23.0, -69, 48, 1, 1, "2", "0.6"), ("A11", "H72", 23, 5, 22.5, -69, 44, 4, 3, "2", "0.3"),
          ("A12", "H72", 17, 5, 20.0, -69, 43, 3, 2, "2", "0.1"), ("A13", "H72", 20, 5, 22.0, -69, 52, 6, 2, "2", "0.3"),
          ("A14", "H72", 13, 5, 17.5, -69, 55, 4, 1, "1", "0.1"), ("A15", "H72", 14, 5, 18.0, -69, 54, 4, 1, "1", "0.4"), ("A16", "H72", 16, 5, 20.0, -69, 10, 4, 3, "", "0.1"),
          ("A17", "H72", 25, 5, 24.5, -69, 13, 9, 4, "", "0.6"),
          ("A18", "H88", 43, 5, 21.6, -69, 12, 26, 12, "1", ""), ("A19", "H88", 27, 5, 17.8, -69, 18, 17, 12, "2", ""), ("A20", "H88", 28, 5, 17.9, -69, 30, 50, 17, "1", ""),
          ("A21", "H88", 30, 5, 18.2, -69, 12, 53, 43, "1", ""), ("A22", "H88", 31, 5, 18.4, -69, 17, 60, 38, "2", ""), ("A23", "H88", 34, 5, 18.8, -69, 12, 91, 29, "2", ""),
          ("A24", "H88", 35, 5, 19.0, -69, 10, 79, 17, "1", ""), ("A25", "H88", 41, 5, 19.7, -69, 9, 86, 60, "1", ""), ("A26", "H88", 46, 5, 22.4, -69, 7, 19, 10, "2", ""),
          ("A27", "H88", 48, 5, 24.0, -69, 10, 48, 12, "2", "")]
SLOPE = 0.29; SEARCH = 120.0; STEP = 15.0; NCTRL = 200; NMIN = 40
DEEP = len(sys.argv) > 1 and sys.argv[1] == "deep"        # third run (amendment of 05:30 UTC): population 20.5..22.0 instead of 18.9..20.5
MLO, MHI = (20.5, 22.0) if DEEP else (18.9, 20.5); PRE = "deep_" if DEEP else "allstar_"
RBINS = np.array([15, 20, 25, 30, 40, 50, 60, 80, 100, 130, 170, 220.0])      # control radii; each cloud is compared with the nearest


def step_for(r):
    """Scan step: 15 arcsec for patches up to 30 arcsec radius, half the radius (rounded to 15 arcsec) above that (large patches change slowly)."""
    return STEP if r <= 30 else float(15 * max(1, round(r / 2.0 / 15)))


def load():
    c = pd.read_parquet(os.path.join(o.ROOT, "work/lmcvar/colors.parquet"), columns=["det", "sid", "m_f062", "m_f087", "m_f158", "m_f184", "sn_f062", "sn_f158", "sn_f087", "sn_f184"])
    refs = []
    for f in sorted(glob.glob(os.path.join(o.ROOT, "work/lmc/lc/wfi*_d1_ref.parquet"))):
        r = pd.read_parquet(f, columns=["sid", "ra", "dec"]); r["det"] = os.path.basename(f)[:5]; refs.append(r)
    d = c.merge(pd.concat(refs), on=["det", "sid"])
    d["C"] = d.m_f062 - d.m_f158; d["C2"] = d.m_f087 - d.m_f184
    return d


def med_excess(tree, V, X, Y, x0, y0, r, nmin=NMIN):
    ro = float(np.clip(4 * r, 60.0, 240.0)); ri = min(2 * r, ro * 0.6)
    idx = np.array(tree.query_ball_point([x0, y0], ro), int)
    if len(idx) < 3 * nmin: return np.nan, 0, 0
    rr = np.hypot(X[idx] - x0, Y[idx] - y0)
    a = V[idx[rr <= r]]; b = V[idx[rr >= ri]]
    a = a[np.isfinite(a)]; b = b[np.isfinite(b)]
    if len(a) < nmin or len(b) < 2 * nmin: return np.nan, len(a), len(b)
    return float(np.median(a) - np.median(b)), len(a), len(b)


def scan(tree, V, X, Y, x0, y0, r):
    st = step_for(r); k = int(SEARCH // st); best = (np.nan, 0, 0, np.nan, np.nan); g = np.arange(-k, k + 1) * st
    for dx in g:
        for dy in g:
            e, na, nb = med_excess(tree, V, X, Y, x0 + dx, y0 + dy, r)
            if np.isfinite(e) and (not np.isfinite(best[0]) or e > best[0]): best = (e, na, nb, dx, dy)
    return best


def count_ratio(tb, tr, x0, y0, r):
    ro = float(np.clip(4 * r, 60.0, 240.0)); ri = min(2 * r, ro * 0.6)
    def n(t, rad): return len(t.query_ball_point([x0, y0], rad))
    bi, ri_ = n(tb, r), n(tr, r); bo = n(tb, ro) - n(tb, ri); rout = n(tr, ro) - n(tr, ri)
    if ri_ < 20 or rout < 50 or bo < 1: return np.nan, bi, ri_
    return (bi / ri_) / (bo / rout), bi, ri_


if __name__ == "__main__":
    d = load(); ra0, dec0 = 80.28, -69.55
    ok = np.isfinite(d.C) & (d.sn_f062 > 20) & (d.sn_f158 > 20)
    mr = d.m_f158 - SLOPE * (d.C - 0.5)
    P = d[ok & (mr > MLO) & (mr < MHI) & (d.C > -1.0) & (d.C < 3.5)]
    X, Y = o.tan_forward(P.ra.values, P.dec.values, ra0, dec0); C = P.C.values
    C2 = np.where((P.sn_f087 > 20) & (P.sn_f184 > 20), P.C2.values, np.nan)
    tree = cKDTree(np.c_[X, Y])
    Bsel = d[(d.sn_f062 > 10) & (d.m_f062 < 21.5)]; Rsel = d[(d.sn_f158 > 10) & (d.m_f158 < 20.0)]
    tb = cKDTree(np.c_[o.tan_forward(Bsel.ra.values, Bsel.dec.values, ra0, dec0)]); tr = cKDTree(np.c_[o.tan_forward(Rsel.ra.values, Rsel.dec.values, ra0, dec0)])
    xmin, xmax, ymin, ymax = np.percentile(X, 0.5), np.percentile(X, 99.5), np.percentile(Y, 0.5), np.percentile(Y, 99.5)
    mean_dens = len(P) / ((xmax - xmin) * (ymax - ymin))          # stars per arcsec^2 (slightly low: gaps included)
    print("population: %d stars; median C = %.3f; mean density %.1f per arcmin^2" % (len(P), np.median(C), mean_dens * 3600))
    rows = []
    for cid, paper, no, rh, rm, dd, dm, a, b, cls, dens in CLOUDS:
        ra, dec = o.precess(15.0 * (rh + rm / 60.0), -(abs(dd) + dm / 60.0), 1975.0); ra, dec = float(ra), float(dec)
        a_am, b_am = (a / PC_PER_ARCMIN, b / PC_PER_ARCMIN) if paper == "H88" else (a, b)
        r = max(15.0, 60.0 * np.sqrt(a_am * b_am) / 2.0)
        x0, y0 = o.tan_forward(ra, dec, ra0, dec0); x0, y0 = float(x0), float(y0)
        nin = len(tree.query_ball_point([x0, y0], r)); nexp = mean_dens * np.pi * r * r
        inside = (xmin < x0 < xmax) and (ymin < y0 < ymax)
        rows.append(dict(id=cid, paper=paper, no=no, ra1975="%d %04.1f" % (rh, rm), dec1975="%d %02d" % (dd, dm), ra_icrs=ra, dec_icrs=dec, a_arcmin=a_am, b_arcmin=b_am, lynds=cls, h72_density=dens,
                         r_arcsec=r, x0=x0, y0=y0, n_at_printed=nin, n_expected=nexp, in_area=inside, in_gap=bool(inside and nin < 0.5 * nexp)))
    T = pd.DataFrame(rows); print(T[["id", "paper", "no", "r_arcsec", "n_at_printed", "n_expected", "in_area", "in_gap"]].round(1).to_string(index=False))
    T = T[T.in_area].reset_index(drop=True)
    rng = np.random.default_rng(20261212)
    T["r_bin"] = [float(RBINS[np.argmin(np.abs(RBINS - r))]) for r in T.r_arcsec]
    radii = sorted(set(T.r_bin)); ctr = []
    while len(ctr) < NCTRL:
        x, y = rng.uniform(xmin + 300, xmax - 300), rng.uniform(ymin + 300, ymax - 300)
        if np.hypot(T.x0 - x, T.y0 - y).min() < 360.0: continue
        ctr.append((x, y))
    CT = []
    for r in radii:
        for k, (x, y) in enumerate(ctr):
            e, na, nb, dx, dy = scan(tree, C, X, Y, x, y, r)
            e0, na0, nb0 = med_excess(tree, C, X, Y, x, y, r)
            cr = count_ratio(tb, tr, x + (dx if np.isfinite(dx) else 0), y + (dy if np.isfinite(dy) else 0), r)[0]
            CT.append(dict(r_arcsec=r, k=k, x=x, y=y, max_excess=e, excess_at_centre=e0, count_ratio_at_max=cr))
        print("controls done r=%.0f" % r, flush=True)
    CT = pd.DataFrame(CT); CT.to_csv(os.path.join(OUT, PRE + "controls.csv"), index=False)
    res = []
    for t in T.itertuples():
        e, na, nb, dx, dy = scan(tree, C, X, Y, t.x0, t.y0, t.r_arcsec)
        e0, na0, nb0 = med_excess(tree, C, X, Y, t.x0, t.y0, t.r_arcsec)
        cc = CT[CT.r_arcsec == t.r_bin]
        rec = dict(excess_max=e, n_in=na, n_out=nb, dx_arcsec=dx, dy_arcsec=dy, excess_at_printed=e0, n_in_printed=na0)
        if np.isfinite(e):
            xm, ym = t.x0 + dx, t.y0 + dy
            ro = float(np.clip(4 * t.r_arcsec, 60.0, 240.0)); ri = min(2 * t.r_arcsec, ro * 0.6)
            idx = np.array(tree.query_ball_point([xm, ym], ro), int); rr = np.hypot(X[idx] - xm, Y[idx] - ym)
            ain = C[idx[rr <= t.r_arcsec]]; aout = C[idx[rr >= ri]]
            bs = [np.median(rng.choice(ain, len(ain))) - np.median(rng.choice(aout, len(aout))) for _ in range(300)]
            e2, n2a, n2b = med_excess(tree, C2, X, Y, xm, ym, t.r_arcsec, nmin=20)
            cr, bi, ri_ = count_ratio(tb, tr, xm, ym, t.r_arcsec)
            rmax, dmax = o.tan_inverse(xm, ym, ra0, dec0)
            rec.update(excess_err=float(np.std(bs)), p_control_max=float((cc.max_excess >= e).mean()), ctrl_median_max=float(cc.max_excess.median()), ctrl_p95_max=float(cc.max_excess.quantile(0.95)),
                       p_control_printed=float((cc.excess_at_centre >= e0).mean()) if np.isfinite(e0) else np.nan, excess_C2_at_max=e2, ratio_C2_C=(e2 / e if e else np.nan),
                       count_ratio_at_max=cr, p_count_ratio=float((cc.count_ratio_at_max <= cr).mean()) if np.isfinite(cr) else np.nan,
                       frac_redder_0p3_in=float((ain > np.median(aout) + 0.3).mean()), frac_redder_0p3_out=float((aout > np.median(aout) + 0.3).mean()), ra_max=float(rmax), dec_max=float(dmax),
                       A_V_equiv=e / 0.68)
        res.append(rec)
    R = pd.concat([T, pd.DataFrame(res)], axis=1)

    def verdict(r):
        if not np.isfinite(r.excess_max): return "not testable (no patch with 40 stars within 2 arcmin)"
        thr = 0.3 if r.lynds in ("3", "4", "3-5", "5") else 0.08
        if r.excess_max >= thr and r.p_control_max <= 0.05: return "confirmed as extinction"
        if r.p_control_max <= 0.05: return "reddening present, smaller than predicted"
        return "not confirmed as extinction"
    R["verdict"] = [verdict(r) for r in R.itertuples()]
    R.to_csv(os.path.join(OUT, PRE + "clouds.csv"), index=False)
    pd.set_option("display.width", 320); pd.set_option("display.max_columns", 40)
    cols = ["id", "paper", "no", "lynds", "h72_density", "r_arcsec", "in_gap", "n_in", "excess_max", "excess_err", "A_V_equiv", "dx_arcsec", "dy_arcsec", "p_control_max", "ctrl_p95_max", "excess_at_printed", "p_control_printed",
            "excess_C2_at_max", "ratio_C2_C", "count_ratio_at_max", "p_count_ratio", "frac_redder_0p3_in", "frac_redder_0p3_out", "verdict"]
    s = R[cols].round(3).to_string(index=False); print(s)
    open(os.path.join(OUT, PRE + "summary.txt"), "w").write("population %d stars, median C %.3f\n" % (len(P), np.median(C)) + s + "\n")
    # whole-field colour map, 20" cells
    cell = 20.0; nx = int((xmax - xmin) / cell) + 1; ny = int((ymax - ymin) / cell) + 1
    ix = ((X - xmin) / cell).astype(int); iy = ((Y - ymin) / cell).astype(int); m = (ix >= 0) & (ix < nx) & (iy >= 0) & (iy < ny)
    g = pd.DataFrame(dict(ix=ix[m], iy=iy[m], C=C[m])).groupby(["iy", "ix"]).C.agg(["median", "count"])
    M = np.full((ny, nx), np.nan); gi = g[g["count"] >= 15]
    M[gi.index.get_level_values(0), gi.index.get_level_values(1)] = gi["median"].values
    np.save(os.path.join(OUT, PRE + "field_colour_map.npy"), M)
    fig, ax = plt.subplots(figsize=(11, 9.5)); med = np.nanmedian(M)
    im = ax.imshow(M, origin="lower", extent=[xmin / 60, xmax / 60, ymin / 60, ymax / 60], cmap="magma", vmin=med - 0.1, vmax=med + 0.45, interpolation="nearest")
    plt.colorbar(im, ax=ax, label="median F062 - F158 (AB), 20 arcsec cells")
    for t in R.itertuples():
        col = "cyan" if t.paper == "H88" else "lime"
        ax.add_patch(plt.Circle((t.x0 / 60, t.y0 / 60), t.r_arcsec / 60, fill=False, color=col, lw=1.0))
        ax.text(t.x0 / 60, t.y0 / 60 + t.r_arcsec / 60 + 0.15, "%s %d" % ("H88" if t.paper == "H88" else "H72", t.no), color=col, fontsize=7, ha="center")
    ax.set_xlim(xmax / 60, xmin / 60); ax.set_xlabel("east offset from 05h21m07s -69d33' (arcmin)"); ax.set_ylabel("north offset (arcmin)")
    ax.set_title("Roman colour map of the LMC bar field with Hodge's dark nebulae (cyan: 1988 list, green: 1972 list; circles of the catalogued area)", fontsize=9)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, PRE + "field_colour_map.png"), dpi=100); plt.close(fig)
    for t in R.itertuples():
        half = max(300.0, 2.5 * t.r_arcsec); cellm = 15.0 if half <= 300 else 30.0; n = int(2 * half / cellm)
        mm = (np.abs(X - t.x0) < half) & (np.abs(Y - t.y0) < half)
        jx = ((X[mm] - t.x0 + half) / cellm).astype(int).clip(0, n - 1); jy = ((Y[mm] - t.y0 + half) / cellm).astype(int).clip(0, n - 1)
        gg = pd.DataFrame(dict(ix=jx, iy=jy, C=C[mm])).groupby(["iy", "ix"]).C.agg(["median", "count"])
        Mm = np.full((n, n), np.nan); N = np.zeros((n, n)); N[gg.index.get_level_values(0), gg.index.get_level_values(1)] = gg["count"].values
        g2 = gg[gg["count"] >= 8]; Mm[g2.index.get_level_values(0), g2.index.get_level_values(1)] = g2["median"].values
        fig, ax = plt.subplots(1, 2, figsize=(10.5, 4.8)); med = np.nanmedian(Mm)
        im = ax[0].imshow(Mm, origin="lower", extent=[-half, half, -half, half], cmap="magma", vmin=med - 0.08, vmax=med + 0.4, interpolation="nearest"); plt.colorbar(im, ax=ax[0], label="median F062 - F158 (AB)")
        im2 = ax[1].imshow(N, origin="lower", extent=[-half, half, -half, half], cmap="gray", interpolation="nearest"); plt.colorbar(im2, ax=ax[1], label="stars per cell (black lanes: detector gaps)")
        for a_ in ax:
            a_.add_patch(plt.Circle((0, 0), t.r_arcsec, fill=False, color="cyan", lw=1.2)); a_.plot([0], [0], "+", color="cyan")
            if np.isfinite(t.dx_arcsec): a_.add_patch(plt.Circle((t.dx_arcsec, t.dy_arcsec), t.r_arcsec, fill=False, color="lime", lw=1.2, ls="--"))
            a_.set_xlim(half, -half); a_.set_xlabel("east offset (arcsec)"); a_.set_ylabel("north offset (arcsec)")
        fig.suptitle("%s: Hodge %s No. %d, class %s. Cyan: printed position and area; green dashed: largest colour excess within 2 arcmin\nexcess %s mag, control p = %s: %s" %
                     (t.id, "1988" if t.paper == "H88" else "1972", t.no, t.lynds or "none", "%.3f +/- %.3f" % (t.excess_max, t.excess_err) if np.isfinite(t.excess_max) else "n/a",
                      "%.3f" % t.p_control_max if np.isfinite(t.excess_max) else "n/a", t.verdict), fontsize=9)
        fig.tight_layout(); fig.savefig(os.path.join(OUT, PRE + "map_%s.png" % t.id), dpi=100); plt.close(fig)
