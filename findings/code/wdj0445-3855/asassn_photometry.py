"""ASAS-SN Sky Patrol V3 differential photometry of WD J0445-3855: rebuilds asassn_seasons.csv from raw light curves.

Light curves: ASAS-SN Sky Patrol V3 (https://asassn-v3.ifa.hawaii.edu), forced photometry, one CSV per star, looked up by Gaia id
(the 13 stars of asassn_stars.csv), release 85548276addd484b, downloaded 2026-12-11. The raw light curves are NOT attached to this
package (about 1.6 MB each); the file headers carry the citation request (Shappee et al. 2014; Kochanek et al. 2017; Sky Patrol V3
paper in prep.; release 85548276addd484b).

Usage:  uv run --with numpy --with pandas python asassn_photometry.py --lc <folder with <gaia_id>.csv files> [--out asassn_seasons.csv]
        uv run --with numpy --with pandas python asassn_photometry.py --lc <folder> --target 4818044770206932608 [--out asassn_neighbour.csv]
  With --target the same statistic is applied to another star (here the red neighbour 35 arcsec away) against the same 12 comparison stars
  (the white dwarf is not used then): only the g season rows and the two block rows are written, plus one row for the star's Gaia DR4 G
  (gaia_dr4_epoch_nbr.csv: number of epochs, standard deviation, mean of the transits after 2017.5 minus the mean before; columns n_epochs, g_std).
  Without --target the output is exactly asassn_seasons.csv as before.
Dependencies: numpy, pandas. Sign: differential magnitude, POSITIVE = FAINTER. Year = 2000.0 + (mjd - 51544.5)/365.25.

Windows, fixed from the Gaia dates and from the yearly solar-conjunction gap (about x.36 to x.48 every year) before any measurement:
  g seasons: season s = [s+0.42, s+1.42); g reference: season 2018-19 = [2018.42, 2019.42).
  V (cameras be, bf): after = [2017.55, 2019.0), before = [2014.0, 2017.45).
Method:
  * keep rows with quality == 0 (all flux measurements, detected or not)
  * match the target and the comparison stars on camera + image_num; keep exposures where every star of that camera is present
  * normalise each star by its own median flux on that camera
  * ensemble = MEDIAN of the normalised fluxes of the comparison stars (the star itself excluded)
  * per-exposure ratio t = star / ensemble; 6-sigma (MAD) clip per star per camera
  * window value = UNWEIGHTED mean of t over exposures; error = cluster bootstrap over nights (1000 draws, fixed seed)
  * dm = -2.5 log10(mean_test / mean_ref); cameras combined by inverse variance of each camera's bootstrap error
  * comparison-star null: the identical statistic with each comparison star as the target against the remaining comparison stars;
    err = max(bootstrap error combined with the excess scatter of the null, pull factor x bootstrap error, bootstrap error)
Table columns: comp_median / comp_sd / comp_min / comp_max = the 12 (or 10) comparison stars' values of the same statistic;
n_comp_as_large = how many have |dm| at least as large as the target's.
"""
import argparse
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
CAMS_V = ["be", "bf"]
CAMS_G = ["bi", "bj", "bm", "bn", "bE", "bF"]
NB = 1000
SEED = 20261210
REF = (2018.42, 2019.42)
VPRE = (2014.0, 2017.45)
RNG = np.random.default_rng(SEED)


def yr(m):
    return 2000.0 + (np.asarray(m) - 51544.5) / 365.25


def load(lc_dir, stars):
    fr = []
    for s in stars:
        r = pd.read_csv(os.path.join(lc_dir, f"{s}.csv"), comment="#")
        r = r[r["quality"] == 0]          # keep quality == 0 rows only (detections and upper limits alike; forced photometry, no detection cut)
        d = pd.DataFrame({"mjd": r.bjd - 2400000.5, "camera": r.camera, "flux_mjy": r.flux, "image_num": r.image_num})
        d["sid"] = s
        fr.append(d)
    d = pd.concat(fr, ignore_index=True)
    return d[d.camera.isin(CAMS_V + CAMS_G)]


def build(d, T):
    """per camera: (meta, N): meta indexed by image_num with mjd, yr, night; N = flux normalised by each star's median, per star"""
    cams = {}
    for cam, g in d.groupby("camera"):
        F = g.pivot_table(index="image_num", columns="sid", values="flux_mjy", aggfunc="first")
        M = g.pivot_table(index="image_num", columns="sid", values="mjd", aggfunc="first")
        present = [s for s in F.columns if F[s].notna().mean() > 0.5]
        if T not in present:
            continue
        F = F[present]
        F = F[F.notna().all(axis=1)]
        mj = M.loc[F.index]
        N = F / F.median()
        out = pd.DataFrame({"mjd": mj.median(axis=1)})
        out["yr"] = yr(out.mjd)
        out["night"] = np.floor(out.mjd - 0.67).astype(int)
        cams[cam] = (out, N)
    return cams


def ratios(cams, star, T):
    """per camera: ratio t = star / median ensemble of the other comparison stars, after a 6-sigma MAD clip"""
    res = {}
    for cam, (meta, N) in cams.items():
        if star not in N.columns:
            continue
        others = [c for c in N.columns if c != T and c != star]
        t = N[star] / N[others].median(axis=1)
        med = t.median()
        mad = 1.4826 * (t - med).abs().median()
        df = meta.copy()
        df["t"] = t
        res[cam] = df[(t - med).abs() < 6 * mad]
    return res


def win_stat(df, lo, hi, nb=NB):
    x = df[(df.yr >= lo) & (df.yr < hi)]
    if x.night.nunique() < 3:
        return np.nan, None, len(x)
    g = x.groupby("night").t.agg(["sum", "size"])
    S, C = g["sum"].values, g["size"].values
    idx = RNG.integers(0, len(S), (nb, len(S)))
    return S.sum() / C.sum(), S[idx].sum(1) / C[idx].sum(1), len(x)


def contrast(r, cam, A, B):
    """dm of window A (test) against window B (reference), one camera: dm, error, n exposures in A, in B"""
    if cam not in r:
        return np.nan, np.nan, 0, 0
    a, ab, na = win_stat(r[cam], *A)
    b, bb, nb_ = win_stat(r[cam], *B)
    if not (np.isfinite(a) and np.isfinite(b)) or a <= 0 or b <= 0:
        return np.nan, np.nan, na, nb_
    with np.errstate(all="ignore"):
        db = -2.5 * np.log10(ab / bb)
    return -2.5 * np.log10(a / b), float(np.nanstd(db)), na, nb_


def combine(vals):
    v = [(m, e) for m, e in vals if np.isfinite(m) and np.isfinite(e) and e > 0]
    if not v:
        return np.nan, np.nan
    w = np.array([1 / e ** 2 for _, e in v])
    m = np.array([x for x, _ in v])
    return float((w * m).sum() / w.sum()), float(1 / np.sqrt(w.sum()))


def null_row(label, R, T, cams, A, B):
    """R: dict star -> ratios. Rows (per camera and combined) for the target with the comparison-star null."""
    rows = []
    for cam in cams + ["comb"]:
        res = {}
        for s, r in R.items():
            if cam == "comb":
                res[s] = combine([contrast(r, c, A, B)[:2] for c in cams])
            else:
                res[s] = contrast(r, cam, A, B)[:2]
        dmT, eT = res[T]
        nul = {s: v for s, v in res.items() if s != T and np.isfinite(v[0])}
        if not np.isfinite(dmT) or len(nul) < 5:
            continue
        nd = np.array([v[0] for v in nul.values()])
        ne = np.array([v[1] for v in nul.values()])
        nsd = float(np.std(nd, ddof=1))
        nmed = float(np.median(nd))
        with np.errstate(all="ignore"):
            k = float(np.sqrt(np.nanmean((nd / ne) ** 2)))
        sys_ = float(np.sqrt(max(0.0, nsd ** 2 - np.mean(ne ** 2))))
        err_emp = float(max(np.hypot(eT, sys_), max(k, 1.0) * eT))
        nA = nB = None
        if cam != "comb":
            _, _, nA, nB = contrast(R[T], cam, A, B)
        rows.append(dict(label=label, camera=cam, dm=round(dmT, 4), err_emp=round(err_emp, 4), null_median=round(nmed, 4),
                         null_sd=round(nsd, 4), null_min=round(float(nd.min()), 4), null_max=round(float(nd.max()), 4), n_null=len(nd),
                         n_null_abs_ge=int((np.abs(nd) >= abs(dmT)).sum()), nA_exp=nA, nB_exp=nB))
    return rows


def spec_list():
    spec = []
    for s in range(2017, 2027):
        spec.append(("g", f"season {s}-{str(s + 1)[2:]}", (s + 0.42, s + 1.42), "season 2018-19", REF, CAMS_G,
                     "partial season (to 2026-11-17); not quoted" if s == 2026 else ""))
    spec.append(("g", "seasons 2024-25 and 2025-26", (2024.42, 2026.42), "seasons 2020-21 to 2023-24", (2020.42, 2024.42), CAMS_G, "the 2024 drop"))
    spec.append(("g", "2024.25-2024.30 (to 2024-04-20)", (2024.25, 2024.30), "season 2018-19", REF, CAMS_G, "last well-sampled weeks before the 2024 gap"))
    spec.append(("g", "2024.50-2024.60 (from 2024-07-02)", (2024.50, 2024.60), "season 2018-19", REF, CAMS_G, "first weeks after the 2024 gap; too few nights to tell"))
    spec.append(("g", "2024.60-2024.70 (from 2024-08-08)", (2024.60, 2024.70), "season 2018-19", REF, CAMS_G, "first well-sampled weeks after the 2024 gap"))
    spec.append(("V", "after 2017.55 (to 2018.73)", (2017.55, 2019.0), "before 2017.45 (from 2014.35)", VPRE, CAMS_V, "size depends on image cuts: 0.07 to 0.17"))
    spec.append(("V", "2017.00-2017.45 (to 2017-04-27)", (2017.0, 2017.45), "2014.35-2016.42", (2014.0, 2016.42), CAMS_V, "last V before the 2017 gap"))
    # appended last so that the random draws of every row above are unchanged: the four seasons together (j1_core.py: 'g block 2020-23 vs 2018')
    spec.append(("g", "seasons 2020-21 to 2023-24", (2020.42, 2024.42), "season 2018-19", REF, CAMS_G, "the four brighter seasons together"))
    return spec


def gaia_summary_row(path, split=2017.5):
    """One row for the Gaia DR4 G of a star: usable transits (g_ok), their standard deviation, mean after `split` minus mean before (positive = fainter)."""
    d = pd.read_csv(path)
    d = d[d.g_ok == 1]
    m, y = d.g_mag.to_numpy(float), d.decimal_year.to_numpy(float)
    pre, post = m[y < split], m[y >= split]
    err = float(np.hypot(post.std(ddof=1) / np.sqrt(len(post)), pre.std(ddof=1) / np.sqrt(len(pre))))
    return dict(band="G", window=f"Gaia DR4 transits after {split}", reference=f"Gaia DR4 transits before {split}", camera="gaia", n_exp=len(post), n_exp_ref=len(pre),
                dm=round(float(post.mean() - pre.mean()), 4), err=round(err, 4), n_epochs=len(m), g_std=round(float(m.std(ddof=1)), 4))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--lc", required=True, help="folder with the Sky Patrol V3 light-curve CSV files, named <gaia_source_id>.csv")
    ap.add_argument("--out", default=None, help="default asassn_seasons.csv, or asassn_neighbour.csv with --target")
    ap.add_argument("--target", type=int, default=None, help="Gaia id of another star to treat as the target (against the 12 comparison stars)")
    ap.add_argument("--gaia-epoch", default=os.path.join(HERE, "gaia_dr4_epoch_nbr.csv"), help="with --target: Gaia DR4 epoch file of that star")
    a = ap.parse_args()
    if a.out is None:
        a.out = os.path.join(HERE, "asassn_seasons.csv" if a.target is None else "asassn_neighbour.csv")
    stars = pd.read_csv(os.path.join(HERE, "asassn_stars.csv"))
    T = int(stars.source_id.iloc[0])
    ids = [int(s) for s in stars.source_id]
    if a.target is not None:
        T = a.target
        ids = [T] + [int(s) for s in stars.source_id.iloc[1:]]
    cams = build(load(a.lc, ids), T)
    R = {s: ratios(cams, s, T) for s in ids}
    rows = []
    for band, win, A, ref, B, cams_, note in spec_list():
        if a.target is not None and not (band == "g" and win.startswith("season") and "2026-27" not in win):
            continue            # the neighbour: g seasons 2017-18 to 2025-26 and the two block rows only
        for r in null_row(win, R, T, cams_, A, B):
            rows.append(dict(band=band, window=win, reference=ref, camera=r["camera"] if r["camera"] != "comb" else "all",
                             n_exp=r["nA_exp"], n_exp_ref=r["nB_exp"], dm=r["dm"], err=r["err_emp"],
                             comp_median=r["null_median"], comp_sd=r["null_sd"], comp_min=r["null_min"], comp_max=r["null_max"],
                             n_comp_as_large=r["n_null_abs_ge"], n_comp=r["n_null"], note=note))
    t = pd.DataFrame(rows)
    if a.target is not None:
        t = pd.concat([t, pd.DataFrame([gaia_summary_row(a.gaia_epoch)])], ignore_index=True)
    for c in ("n_comp_as_large", "n_comp", "n_epochs"):
        if c in t.columns:
            t[c] = t[c].astype("Int64")
    for c in ("n_exp", "n_exp_ref"):
        s = t[t.camera != "all"].groupby(["band", "window"])[c].sum()
        t.loc[t.camera == "all", c] = [s.get((b, w)) for b, w in t.loc[t.camera == "all", ["band", "window"]].itertuples(index=False)]
        t[c] = t[c].astype("Int64")
    t.to_csv(a.out, index=False)
    print(len(t), "rows written to", a.out)
    print(t[t.camera == "all"].to_string(index=False))


if __name__ == "__main__":
    main()
