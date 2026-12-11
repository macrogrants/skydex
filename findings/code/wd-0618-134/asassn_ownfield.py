"""ASAS-SN own-field test for WD 0618+134: the star against 12 comparison stars of its own field, in the same exposures.

Regenerates asassn_ownfield_comparison.csv and asassn_ownfield_windows.csv from the raw Sky Patrol V3 light curves.
THE RAW LIGHT CURVES ARE NOT SHIPPED; download the 13 light curves (the star and its 12 comparison stars, listed in
asassn_comparison_stars.csv) from https://asassn-v3.ifa.hawaii.edu by Gaia id, as csv, into one folder named <gaia id>.csv.

Usage:
    uv run --with numpy --with pandas python asassn_ownfield.py --lc-dir LC_FOLDER --stars asassn_comparison_stars.csv [--out-dir .]
--stars is a csv with a column source_id (read as text): the comparison stars, such as asassn_comparison_stars.csv. The star
itself (--target, default Gaia DR4 3332449083268903296) is dropped from the list if present; its light curve is read as well.

Sign convention: magnitudes, positive = fainter, so the brightening is negative.  Year = 2000.0 + (mjd - 51544.5)/365.25.

Statistic.  Quality-0 rows only.  For each exposure (matched on camera and image_num), R = target flux divided by the
inverse-variance mean of the comparison stars' fluxes, each comparison star first divided by its own per-camera median.
Exposures need at least (n_comparison - 2) comparison stars and are clipped at 5 robust sigma of R.  The level of a time
window is the weighted mean of R (weights 1/sigma_R^2); value = -2.5 log10(level_window / level_BASE).  The statistical error
of a level is the largest of a night-cluster error, a 400-draw night bootstrap and the formal error inflated by sqrt(chi2_nu)
of the base-window nightly means; the two levels are combined in quadrature.  The null: each comparison star measured as
if it were the target against the other 11; null_sd is the sd of those 12 values and err_total = hypot(err_stat, null_sd).
Cameras are combined with inverse-variance weights of their err_stat.  The bootstrap uses one seeded generator (12345)
and is drawn in a fixed order, so the output is reproducible.
"""
import argparse
import os

import numpy as np
import pandas as pd

GC = ["bC", "bG", "bk", "bo", "bs"]  # the five g cameras that cover the star
BASE, EVENT, AFTER = (2018.0, 2022.0), (2022.48, 2023.48), (2023.85, 2100.0)
# Gaia DR4 G of the star and of the G 17.5 neighbour 22.8 arcsec away; flux ratio r is used for the blend column
G_STAR, G_NEIGHBOUR = 14.92908, 17.51082
RNG = np.random.default_rng(12345)


def year(mjd):
    return 2000.0 + (mjd - 51544.5) / 365.25


def year_of_date(s):
    return year(pd.Timestamp(s).to_julian_date() - 2400000.5)


def load(lc_dir, sid):
    """Quality-0 rows of one Sky Patrol V3 csv light curve (header lines start with '#')."""
    d = pd.read_csv(os.path.join(lc_dir, f"{sid}.csv"), comment="#")
    d = d[d.quality == 0].copy()
    d["mjd"] = d.bjd - 2400000.5
    d = d.rename(columns={"flux": "flux_mjy", "flux_err": "flux_err_mjy"})
    return d[["camera", "image_num", "mjd", "flux_mjy", "flux_err_mjy"]]


def build(lc_dir, ids):
    """Flux, error and time tables indexed by (camera, image_num), one column per star."""
    fr = {}
    for s in ids:
        d = load(lc_dir, s)
        d = d[np.isfinite(d.flux_mjy) & (d.flux_err_mjy > 0)]
        fr[s] = d.drop_duplicates(["camera", "image_num"]).set_index(["camera", "image_num"])
    F = pd.DataFrame({s: fr[s].flux_mjy for s in ids})
    E = pd.DataFrame({s: fr[s].flux_err_mjy for s in ids})
    M = pd.DataFrame({s: fr[s].mjd for s in ids})
    meta = pd.DataFrame({"mjd": M.median(axis=1)})
    meta["camera"] = F.index.get_level_values(0)
    meta["yr"] = year(meta.mjd)
    return F, E, meta


def differential(F, E, meta, s, comps, clip=5.0):
    """Per-exposure ratio R of star s to the ensemble of comps, for every camera."""
    minpres = len(comps) - 2
    out = []
    for cam in sorted(meta.camera.unique()):
        idx = (meta.camera == cam).values
        f, e = F.loc[idx, s], E.loc[idx, s]
        fc, ec = F.loc[idx, comps], E.loc[idx, comps]
        nrm = fc.median()
        fn, en = fc / nrm, ec / nrm
        w = (1 / en ** 2).where(fn.notna())
        n = fn.notna().sum(axis=1)
        W = w.sum(axis=1)
        ens = (fn * w).sum(axis=1) / W
        ense = 1 / np.sqrt(W)
        ok = f.notna() & (n >= minpres) & (W > 0)
        mt = meta.loc[idx][ok.values]
        R = f[ok] / ens[ok]
        sR = np.sqrt(e[ok] ** 2 + (f[ok] * ense[ok] / ens[ok]) ** 2) / ens[ok]
        x = pd.DataFrame({"R": R.values, "sR": sR.values, "f": f[ok].values, "e": e[ok].values,
                          "ens": ens[ok].values, "ense": ense[ok].values,
                          "mjd": mt.mjd.values, "yr": mt.yr.values, "image_num": R.index.get_level_values(1)})
        x["camera"] = cam
        if clip:
            r = x.R / x.R.median()
            mad = 1.4826 * np.median(np.abs(r - 1))
            x = x[np.abs(r - 1) < clip * max(mad, 1e-3)]
        x = x.sort_values("mjd")
        x["night"] = np.cumsum(np.r_[0, np.diff(x.mjd.values) > 0.3])
        out.append(x)
    return pd.concat(out, ignore_index=True)


def level(x, lo, hi, col="R", ecol="sR", nboot=400):
    """Weighted mean level of a window and its error estimates."""
    s = x[(x.yr >= lo) & (x.yr < hi)]
    if len(s) == 0:
        return None
    w = 1 / s[ecol].values ** 2
    L = (w * s[col].values).sum() / w.sum()
    formal = 1 / np.sqrt(w.sum())
    g = pd.DataFrame({"n": s.night.values, "w": w, "wr": w * s[col].values}).groupby("n").sum()
    N = len(g)
    mn, Wn = (g.wr / g.w).values, g.w.values
    cluster = np.sqrt(N / (N - 1) * ((Wn * (mn - L)) ** 2).sum()) / Wn.sum() if N >= 3 else np.nan
    boot = np.nan
    if N >= 3 and nboot:
        ii = RNG.integers(0, N, (nboot, N))
        boot = np.std((g.wr.values[ii]).sum(axis=1) / (Wn[ii]).sum(axis=1))
    return dict(L=L, formal=formal, cl=cluster, boot=boot, nn=N, ne=len(s), nights_mn=mn, nights_W=Wn)


def chi_infl(lb):
    """sqrt(chi2_nu) of the nightly means about the window mean, at least 1."""
    mn, Wn = lb["nights_mn"], lb["nights_W"]
    if len(mn) < 3:
        return 1.0
    L = (mn * Wn).sum() / Wn.sum()
    return max(1.0, np.sqrt(((mn - L) ** 2 * Wn).sum() / (len(mn) - 1)))


def change(x, win, base=BASE, col="R", ecol="sR"):
    """Window minus base for one star on one camera: value (mag) and statistical error."""
    lw, lb = level(x, *win, col=col, ecol=ecol), level(x, *base, col=col, ecol=ecol)
    if lw is None or lb is None or lb["nn"] < 5:
        return None
    infl = chi_infl(lb)
    ew = np.nanmax([lw["cl"], lw["boot"], lw["formal"] * infl])
    eb = np.nanmax([lb["cl"], lb["boot"], lb["formal"] * infl])
    return dict(v=-2.5 * np.log10(lw["L"] / lb["L"]), err=1.0857 * np.hypot(ew / lw["L"], eb / lb["L"]),
                nn=lw["nn"], ne=lw["ne"])


def combine(per):
    """Inverse-variance combination of the per-camera changes."""
    ks = [k for k in per if per[k] is not None]
    if not ks:
        return None
    w = np.array([1 / per[k]["err"] ** 2 for k in ks])
    v = np.array([per[k]["v"] for k in ks])
    return dict(v=(w * v).sum() / w.sum(), err=1 / np.sqrt(w.sum()),
                nn=sum(per[k]["nn"] for k in ks), ne=sum(per[k]["ne"] for k in ks))


def window_table(res, win, label, target, comps):
    """Rows (one per camera plus 'combined') for one window, with the comparison-star null."""
    stars = [target] + list(comps)
    per = {s: {cam: change(res[s][res[s].camera == cam], win) for cam in GC} for s in stars}
    comb = {s: combine(per[s]) for s in stars}
    rows = []
    for k in GC + ["combined"]:
        get = (lambda s: per[s][k]) if k != "combined" else (lambda s: comb[s])
        t = get(target)
        if t is None:
            continue
        nv = np.array([get(c)["v"] for c in comps if get(c) is not None])
        sd = np.std(nv, ddof=1) if len(nv) > 2 else np.nan
        rows.append(dict(window=label, lo=round(win[0], 4), hi=round(min(win[1], 2027.0), 4), camera=k,
                         value=t["v"], err_stat=t["err"], null_sd=sd,
                         n_null_as_extreme=int((np.abs(nv) >= abs(t["v"])).sum()),
                         err_total=np.hypot(t["err"], sd) if np.isfinite(sd) else np.nan,
                         n_nights=t["nn"], n_exp=t["ne"], null_values=nv))
    return rows


def windows():
    q3 = [("2022-04-19", "2022-05-02"), ("2022-08-01", "2022-08-31"), ("2022-09-01", "2023-04-17"),
          ("2023-08-01", "2023-09-08"), ("2023-09-09", "2023-09-25"), ("2023-10-01", "2023-10-31"),
          ("2023-11-03", "2023-12-31")]
    seasons = [(f"season {k}-{str(k + 1)[2:]}", (k + 0.48, k + 1.48)) for k in range(2018, 2027)]
    cal = [(f"Q3 {a} to {b}", (year_of_date(a), year_of_date(pd.Timestamp(b) + pd.Timedelta(days=1)))) for a, b in q3]
    return [("Q1 EVENT", EVENT), ("Q2 AFTER", AFTER)] + seasons + cal


def ensemble_shift(F, E, meta, target, comps, win):
    """Per camera: change of the comparison ensemble's own level, and of the target's raw flux (no comparison stars)."""
    xall = differential(F, E, meta, target, comps, clip=None)
    out = {}
    for cam in GC:
        x = xall[xall.camera == cam]
        e_ens = change(x.assign(R=x.ens), win, ecol="ense")
        raw = change(x.assign(R=x.f), win, ecol="e")
        out[cam] = (e_ens["v"] if e_ens else np.nan, raw["v"] if raw else np.nan)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lc-dir", required=True, help="folder with <gaia id>.csv Sky Patrol V3 light curves (13 files)")
    ap.add_argument("--stars", required=True, help="csv with a source_id column: the comparison stars (the target may be in it)")
    ap.add_argument("--target", default="3332449083268903296", help="Gaia id of the star (default WD 0618+134)")
    ap.add_argument("--out-dir", default=".", help="where to write the two csv files (default: here)")
    a = ap.parse_args()
    st = pd.read_csv(a.stars, dtype={"source_id": str})
    target = a.target
    comps = [x for x in st.source_id if x != target]
    ids = [target] + comps
    F, E, meta = build(a.lc_dir, ids)
    res = {target: differential(F, E, meta, target, comps)}
    for c in comps:
        res[c] = differential(F, E, meta, c, [x for x in comps if x != c])

    rows = []
    for lab, w in windows():
        rows += window_table(res, w, lab, target, comps)
    W = pd.DataFrame(rows)

    # ---- asassn_ownfield_windows.csv
    cols = ["window", "lo", "hi", "camera", "value", "err_total", "err_stat", "null_sd", "n_null_as_extreme", "n_nights", "n_exp"]
    out = W[cols].copy()
    for c in ["value", "err_total", "err_stat", "null_sd"]:
        out[c] = out[c].round(4)
    out.to_csv(os.path.join(a.out_dir, "asassn_ownfield_windows.csv"), index=False)

    # ---- asassn_ownfield_comparison.csv : Q1 per camera + combined
    cams = GC + ["combined"]

    def g(win, col):
        return W[W.window == win].set_index("camera")[col].reindex(cams)

    ev, af, am = "Q1 EVENT", "Q2 AFTER", "Q3 2022-04-19 to 2022-05-02"
    P = pd.DataFrame({"camera": cams})
    P["event_minus_base"] = g(ev, "value").values
    P["event_err"] = g(ev, "err_total").values
    P["event_null_sd"] = g(ev, "null_sd").values
    P["event_comps_as_large_of_12"] = g(ev, "n_null_as_extreme").values
    nulls = W[W.window == ev].set_index("camera").null_values
    P["event_comp_max_abs"] = [np.abs(nulls[k]).max() for k in cams]
    P["event_camera_nights"] = g(ev, "n_nights").values
    P["event_exposures"] = g(ev, "n_exp").values
    em = ensemble_shift(F, E, meta, target, comps, EVENT)
    P["comp_ensemble_shift"] = [em[k][0] for k in GC] + [np.nan]
    P["no_comparison_shift"] = [em[k][1] for k in GC] + [np.nan]
    w = (1 / g(ev, "err_stat").iloc[:5] ** 2).values
    P.loc[5, "comp_ensemble_shift"] = (w * P.comp_ensemble_shift.iloc[:5].values).sum() / w.sum()
    P.loc[5, "no_comparison_shift"] = (w * P.no_comparison_shift.iloc[:5].values).sum() / w.sum()
    P["after_minus_base"] = g(af, "value").values
    P["after_err"] = g(af, "err_total").values
    P["after_comps_as_large_of_12"] = g(af, "n_null_as_extreme").values
    cs = W[W.window.str.startswith("season") & ~W.window.isin(["season 2022-23", "season 2026-27"])]
    cs = cs[(cs.camera == "combined") | (cs.n_nights >= 8)]
    P["other_seasons_max_abs"] = cs.groupby("camera").value.agg(lambda x: x.abs().max()).reindex(cams).values
    P["aprmay2022_minus_base"] = g(am, "value").values
    P["aprmay2022_err"] = g(am, "err_total").values
    P["aprmay2022_camera_nights"] = g(am, "n_nights").values
    r = 10 ** (-0.4 * (G_NEIGHBOUR - G_STAR))
    P["g175_neighbour_factor_needed"] = (1 + (10 ** (-0.4 * P.event_minus_base) - 1) * (1 + r) / r).round(2)
    keep_int = ["event_comps_as_large_of_12", "event_camera_nights", "event_exposures", "after_comps_as_large_of_12", "aprmay2022_camera_nights"]
    for c in P.columns:
        if c not in ["camera", "g175_neighbour_factor_needed"] + keep_int:
            P[c] = P[c].round(4)
    for c in keep_int:
        P[c] = P[c].astype("Int64")
    P.to_csv(os.path.join(a.out_dir, "asassn_ownfield_comparison.csv"), index=False)
    print(P.to_string())


if __name__ == "__main__":
    main()
