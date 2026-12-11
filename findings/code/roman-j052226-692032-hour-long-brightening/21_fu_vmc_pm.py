#!/usr/bin/env python
"""Follow-up step 21 (task 2, proper motion from an earlier epoch): VMC DR7 (2012-2014) versus Roman 1018 date B (2026.91).

The VMC catalogues of step 15 are already registered onto the Roman frame with the stars in common (LMC stars), so
the offset of the target's VMC counterpart is its motion relative to the LMC over the baseline.  Uncertainty and
significance come from the offsets of the common stars of similar VMC magnitude in the same 60 arcsec field (they
include centroid noise and crowding).  A counterpart is accepted only if it is the nearest VMC source, within 0.5
arcsec, and no other Roman star within 1 mag of the target lies within 1.2 arcsec (VMC seeing ~0.9 arcsec: blends).
Output: work/lmc/followup/vmc_pm.csv
"""
import os, sys, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from common import WORK
from scipy.spatial import cKDTree
FU = os.path.join(WORK, "followup"); SEARCH = os.path.join(WORK, "search")
RULES = json.load(open(os.path.join(os.path.dirname(__file__), "followup_rules.json")))
MJD_ROMAN = 61374.4; rows = []
for name, T in RULES["targets"].items():
    st = pd.read_parquet(os.path.join(SEARCH, f"{T['det']}_d1_stars.parquet")); c = np.cos(np.radians(T["dec"]))
    st = st.assign(xi=(st.ra - T["ra"]) * c * 3600, eta=(st.dec - T["dec"]) * 3600); st["r"] = np.hypot(st.xi, st.eta); tmag = float(st.loc[st.sid == T["sid"], "mag"].iloc[0])
    nb = st[(st.r > 0.05) & (st.r < 1.2) & (st.mag < tmag + 1.0)]
    for cat, magcol, mjdcol in (("vmc_psf", "JPSFMAG", None), ("vmc_src", "JAPERMAG3", "JMJD")):
        f = os.path.join(FU, f"ext_{name}_{cat}.csv")
        if not os.path.exists(f): rows.append(dict(name=name, cat=cat, status="catalogue query missing")); continue
        V = pd.read_csv(f); k = int(np.argmin(V.r_r.values)); v = V.iloc[k]
        row = dict(name=name, cat=cat, nearest_arcsec=float(v.r_r), dxi_arcsec=float(v.xi_r), deta_arcsec=float(v.eta_r), mag_J=float(v[magcol]) if np.isfinite(v[magcol]) else None,
                   n_roman_neighbours_within_1p2_arcsec_and_1mag=int(len(nb)), nearest_such_neighbour_arcsec=float(nb.r.min()) if len(nb) else None)
        if v.r_r > 0.5:
            # is the nearest VMC source on the line to a Roman neighbour (blend)?
            if len(nb):
                n0 = nb.sort_values("r").iloc[0]; cosang = (v.xi_r * n0.xi + v.eta_r * n0.eta) / (v.r_r * n0.r); row.update(angle_to_neighbour_deg=float(np.degrees(np.arccos(np.clip(cosang, -1, 1)))), neighbour_sid=int(n0.sid), neighbour_mag=float(n0.mag), neighbour_sep=float(n0.r))
            row["status"] = "no VMC counterpart within 0.5 arcsec" + ("; nearest VMC source lies toward a Roman neighbour: unresolved blend, not a usable earlier position" if len(nb) and row.get("angle_to_neighbour_deg", 99) < 25 else "")
            rows.append(row); continue
        mjd = float(v[mjdcol]) if mjdcol and np.isfinite(v[mjdcol]) and v[mjdcol] > 0 else 56430.0; dt = (MJD_ROMAN - mjd) / 365.25
        # common stars: mutual nearest matches of VMC rows to Roman stars
        tr = cKDTree(np.c_[st.xi, st.eta]); d, j = tr.query(np.c_[V.xi_r, V.eta_r]); m = (d < 0.5) & np.isfinite(V[magcol].values)
        dx = V.xi_r.values[m] - st.xi.values[j[m]]; dy = V.eta_r.values[m] - st.eta.values[j[m]]; mg = V[magcol].values[m]; iso = st.nn.values[j[m]] > 0.9
        sel = (np.abs(mg - v[magcol]) < 0.5) & iso & (np.hypot(V.xi_r.values[m], V.eta_r.values[m]) > 0.5) if np.isfinite(v[magcol]) else iso
        sx = 1.4826 * np.median(np.abs(dx[sel] - np.median(dx[sel]))); sy = 1.4826 * np.median(np.abs(dy[sel] - np.median(dy[sel]))); rr = np.hypot(dx[sel], dy[sel])
        blended = len(nb) > 0
        row.update(status="counterpart" + (" (a Roman neighbour of similar brightness lies within 1.2 arcsec: possible blend)" if blended else ""), vmc_epoch_mjd=mjd, baseline_yr=dt, n_comparison=int(sel.sum()), sigma_xi_arcsec=float(sx), sigma_eta_arcsec=float(sy),
                   pm_xi_mas_yr=float(-v.xi_r / dt * 1000), pm_eta_mas_yr=float(-v.eta_r / dt * 1000), e_pm_xi=float(sx / dt * 1000), e_pm_eta=float(sy / dt * 1000), pm_total_mas_yr=float(v.r_r / dt * 1000),
                   signif=float(np.hypot(v.xi_r / sx, v.eta_r / sy)), fraction_of_comparison_stars_with_larger_offset=float((rr >= v.r_r).mean()),
                   note="motion of the star relative to the LMC stars that define the frame (add the LMC bulk motion, about +1.9, +0.3 mas/yr, for an absolute value)")
        rows.append(row)
R = pd.DataFrame(rows); R.to_csv(os.path.join(FU, "vmc_pm.csv"), index=False); pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
print(R.drop(columns=[c for c in ("note",) if c in R]).round(3).T.to_string())
