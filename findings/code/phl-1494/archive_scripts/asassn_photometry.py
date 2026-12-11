"""ASAS-SN g-band differential photometry of PHL 1494 (Gaia DR4 5106303390063163008): rebuilds asassn_window_offsets.csv
(and asassn_checks.csv) from Sky Patrol V3 light-curve files.

Usage:  uv run --with numpy --with pandas python archive_scripts/asassn_photometry.py --lc <folder> [--out <folder>]
  <folder> holds one <gaia_source_id>.csv per star of asassn_stars.csv (the target and 12 comparison stars). --out defaults to the
  package folder; give another folder to compare against the shipped tables. Dependencies: numpy, pandas. Needs no network.

How the light curves were obtained (they are NOT attached to the entry; ASAS-SN asks that they be cited):
  Sky Patrol V3, https://asassn-v3.ifa.hawaii.edu, forced photometry requested by Gaia id for each of the 13 stars, release
  85548276addd484b, light-curve files in the SP3-CSV format. Only rows with quality == 0 are used; non-detections are kept (their
  flux, which can be zero or negative, is used as it is). Cite: Shappee et al. 2014, ApJ 788, 48; Kochanek et al. 2017, PASP 129, 104502;
  Shappee, Kochanek, Stanek et al., Sky Patrol V3 paper, in preparation. See https://asassn-v3.ifa.hawaii.edu/docs/citation.html

Method (the code below is the judge's pipeline, merged from jcore.py and j7_package_table.py). Sign: positive = fainter.
Per camera, per exposure (camera, image_num) in field F0310-18_1799:
  n_s = flux_s / median(flux_s over that camera's exposures)          (quality-0 rows only, non-detections kept)
  E   = plain mean of n_j over the comparison stars j available (at least 8 of them; the star itself and the target excluded)
  d   = n_star / E
Window level R = mean of d weighted by sky noise, 10**(0.8 * (limit - median limit)), limit = the 5-sigma limiting magnitude of the exposure
(weight "none" = every exposure equal). Value per camera = -2.5 log10(R_window / R_reference). Cameras are combined with fixed weights
1 / [s_c^2 (1/n_window + 1/n_reference)], s_c = robust scatter of d in that camera over all its exposures. Reference window REF = 2023-07-01 to 2025-03-31.
Each comparison star is measured the same way as if it were the target (against the other 11 comparison stars); their spread is the error
used in the entry (column null_sd below). Cameras: g band bs, bk, bo, bG, bC.
"""
import argparse
import datetime
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
FIELD = "F0310-18_1799"
GCAM = ["bs", "bk", "bo", "bG", "bC"]


def mjd_date(y, m, d):
    return float((datetime.date(y, m, d) - datetime.date(1858, 11, 17)).days)


def mjd_year(y):
    return 51544.5 + (y - 2000.0) * 365.25


REF = (mjd_date(2023, 7, 1), mjd_date(2025, 4, 1))
WINDOWS = [("2018-07-05..2019-05-15", (mjd_date(2018, 7, 5), mjd_year(2019.37)))] + \
    [(f"{Y}-{(Y + 1) % 100:02d} season", (mjd_year(Y + 0.37), mjd_year(Y + 1.37))) for Y in range(2019, 2023)] + \
    [("2023-07-01..2024-05-15 (REF part 1)", (REF[0], mjd_year(2024.37))), ("2024-05-16..2025-03-31 (REF part 2)", (mjd_year(2024.37), REF[1])),
     ("2025-08-13..2026-03-31 (TEST-A)", (mjd_date(2025, 8, 13), mjd_date(2026, 4, 1))), ("2026-07-01..2026-11-18 (TEST-B)", (mjd_date(2026, 7, 1), 1e9))]
TEST_A, TEST_B = WINDOWS[-2][1], WINDOWS[-1][1]


def load(lc_dir, ids):
    """Quality-0 rows of the field, mjd = bjd - 2400000.5, flux in mJy; per camera pivot tables indexed by exposure (image_num)."""
    fr = []
    for s in ids:
        d = pd.read_csv(os.path.join(lc_dir, f"{s}.csv"), comment="#")
        d = d[(d.quality == 0) & (d.field == FIELD)].copy()
        d["star"] = s
        d["mjd"] = d.bjd - 2400000.5
        fr.append(d)
    L = pd.concat(fr, ignore_index=True)
    L = L[np.isfinite(L.flux)]
    tid = ids[0]
    P = {}
    for c, g in L.groupby("camera"):
        F = g.pivot_table(index="image_num", columns="star", values="flux", aggfunc="first")
        F = F[F[tid].notna()]                                   # exposures where the target was measured
        Lim = g.pivot_table(index="image_num", columns="star", values="limit", aggfunc="first").reindex(F.index)
        M = g.pivot_table(index="image_num", columns="star", values="mjd", aggfunc="first").reindex(F.index)
        mjd = M[tid]
        P[c] = dict(F=F, Lim=Lim, mjd=mjd, night=np.floor(mjd - 0.6).astype(int), band=g.band.iloc[0],
                    ferr=g.pivot_table(index="image_num", columns="star", values="flux_err", aggfunc="first").reindex(F.index))
    return P


class Stat:
    """Window statistic for one star, with cached per-camera d series."""

    def __init__(self, P, tid, comps_all, cams, comps=None, minc=8, weight="none"):
        self.P, self.tid, self.comps_all, self.cams, self.comps, self.minc, self.weight = P, tid, comps_all, cams, comps, minc, weight
        self.cache = {}

    def dseries(self, c, t):
        """Differential normalised flux of star t in camera c; NaN where the ensemble is too thin."""
        F = self.P[c]["F"]
        cs = [s for s in (self.comps if self.comps is not None else self.comps_all) if s != t and s != self.tid and s in F.columns]
        N = F[cs + [t]] / F[cs + [t]].median()
        ok = N[cs].notna().sum(axis=1) >= min(self.minc, len(cs))
        E = N[cs].mean(axis=1)
        d = N[t] / E
        d[~ok | (E <= 0.3)] = np.nan
        return d

    def d(self, c, t):
        k = (c, t)
        if k not in self.cache:
            d = self.dseries(c, t)
            w = pd.Series(1.0, index=d.index)
            if self.weight == "limit":
                lim = self.P[c]["Lim"][t]
                w = 10 ** (0.8 * (lim - lim.median()))
            s = 1.4826 * np.nanmedian(np.abs(d - np.nanmedian(d)))
            self.cache[k] = (d, w, s)
        return self.cache[k]

    def value(self, t, A, B):
        vals, wts, out = [], [], {}
        for c in self.cams:
            if c not in self.P:
                continue
            d, w, s = self.d(c, t)
            mjd = self.P[c]["mjd"]
            R, n = [], []
            for (a, b) in (A, B):
                m = (mjd >= a) & (mjd < b) & d.notna()
                x, ww = d[m].values, w[m].values
                if len(np.unique(self.P[c]["night"][m].values)) < 3:     # at least 3 nights in each window
                    R = None
                    break
                R.append(np.sum(x * ww) / np.sum(ww))
                n.append(int(m.sum()))
            if R is None or R[0] <= 0 or R[1] <= 0:
                continue
            v = -2.5 * np.log10(R[0] / R[1])
            vals.append(v)
            wts.append(1.0 / (s ** 2 * (1 / n[0] + 1 / n[1])))
            out[c] = (v, n[0], n[1])
        if not vals:
            return np.nan, out
        return float(np.dot(vals, wts) / np.sum(wts)), out


def run(P, tid, comps_all, A, B, cams, weight="none"):
    """Target value, per-camera values, and the null values of the 12 comparison stars (each against the other 11)."""
    v, pc = Stat(P, tid, comps_all, cams, weight=weight).value(tid, A, B)
    nul = {}
    for j in comps_all:
        others = [s for s in comps_all if s != j]
        nul[j] = Stat(P, tid, comps_all, cams, comps=others + [j], weight=weight).value(j, A, B)[0]
    nv = np.array([x for x in nul.values() if np.isfinite(x)])
    return dict(value=v, null_sd=float(np.std(nv, ddof=1)), percam=pc, n_test=sum(x[1] for x in pc.values()), n_ref=sum(x[2] for x in pc.values()), nulls=nul)


def window_table(P, tid, comps_all):
    rows = []
    for nm, w in WINDOWS:
        r = run(P, tid, comps_all, w, REF, GCAM, weight="limit")
        per = {c: run(P, tid, comps_all, w, REF, [c], weight="limit") for c in GCAM}
        for s in [tid] + comps_all:
            role = "target" if s == tid else "comparison"
            v = r["value"] if s == tid else r["nulls"][s]
            rows.append(dict(window=nm, star=s, role=role, camera="all", offset_mag=round(v, 4), n_exp=r["n_test"], n_ref=r["n_ref"]))
            for c in GCAM:
                pc = per[c]
                if not np.isfinite(pc["value"]):
                    continue
                v = pc["value"] if s == tid else pc["nulls"][s]
                rows.append(dict(window=nm, star=s, role=role, camera=c, offset_mag=round(v, 4) if np.isfinite(v) else np.nan,
                                 n_exp=pc["percam"].get(c, (0, 0, 0))[1], n_ref=pc["percam"].get(c, (0, 0, 0))[2]))
    return pd.DataFrame(rows)


def checks_table(P, tid, comps_all):
    """The values of the entry's 'Left out' list that the window table does not hold. err_mag = scatter of the 12 comparison stars."""
    rows = []

    def add(name, r, definition):
        rows.append(dict(name=name, value_mag=round(r["value"], 4), err_mag=round(r["null_sd"], 4), n_exp=r["n_test"], definition=definition))

    nobG = [c for c in GCAM if c != "bG"]
    add("window_A_without_bG", run(P, tid, comps_all, TEST_A, REF, nobG, "limit"), "2025-08-13..2026-03-31 against REF, cameras bs, bk, bo, bC (bG left out), sky-noise weighted")
    add("window_B_without_bG", run(P, tid, comps_all, TEST_B, REF, nobG, "limit"), "2026-07-01..2026-11-18 against REF, cameras bs, bk, bo, bC (bG left out), sky-noise weighted")
    add("window_A_equal_weight", run(P, tid, comps_all, TEST_A, REF, GCAM, "none"), "2025-08-13..2026-03-31 against REF, five cameras, every exposure weighted equally")
    add("window_B_equal_weight", run(P, tid, comps_all, TEST_B, REF, GCAM, "none"), "2026-07-01..2026-11-18 against REF, five cameras, every exposure weighted equally")
    add("window_A_dec16_mar31", run(P, tid, comps_all, (mjd_date(2025, 12, 16), mjd_date(2026, 4, 1)), REF, GCAM, "limit"),
        "2025-12-16..2026-03-31 against REF, five cameras, sky-noise weighted")
    sn = np.concatenate([(P[c]["F"][tid] / P[c]["ferr"][tid]).dropna().values for c in GCAM if c in P])
    rows.append(dict(name="median_single_exposure_snr", value_mag=round(float(np.median(sn)), 2), err_mag=np.nan, n_exp=len(sn),
                     definition="median of flux / flux_err of the target over all its quality-0 exposures in the five g cameras (value is a ratio, not magnitudes)"))
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lc", required=True, help="folder with <gaia_source_id>.csv Sky Patrol V3 light curves")
    ap.add_argument("--out", default=PKG, help="folder to write asassn_window_offsets.csv and asassn_checks.csv into (default: the package folder)")
    a = ap.parse_args()
    st = pd.read_csv(os.path.join(PKG, "asassn_stars.csv"), dtype={"source_id": str})
    ids = list(st.source_id)                                    # target first
    P = load(a.lc, ids)
    T = window_table(P, ids[0], ids[1:])
    C = checks_table(P, ids[0], ids[1:])
    os.makedirs(a.out, exist_ok=True)
    T.to_csv(os.path.join(a.out, "asassn_window_offsets.csv"), index=False)
    C.to_csv(os.path.join(a.out, "asassn_checks.csv"), index=False)
    print(len(T), "rows in asassn_window_offsets.csv;", len(C), "rows in asassn_checks.csv")
    print(C.to_string())


if __name__ == "__main__":
    main()
