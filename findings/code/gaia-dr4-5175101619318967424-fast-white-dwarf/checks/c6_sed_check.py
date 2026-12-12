"""Photometric cross-check of the parallaxes, and the infrared question.

A white dwarf's colour fixes its temperature, and its radius (hence absolute
brightness) depends almost only on its mass. So colour + apparent brightness +
an assumed mass give a distance that owes nothing to Gaia's parallax. This
script fits the Montreal cooling models (Bedard et al. 2020; pure-hydrogen and
pure-helium atmospheres, 0.4-1.2 solar masses) to the Pan-STARRS1 g r i z y
magnitudes measured in c3_archival_pm.py and reports
  - the distance a typical 0.6 solar-mass white dwarf of this colour would have;
  - the mass the Gaia parallax implies;
  - the mass the star would need for its tangential velocity to be 150 or 120 km/s.
It also compares the one infrared measurement that exists (VHS J, Ks) with the
models, which is all that can be said about the original "infrared-faint"
claim: there is no second infrared data set deep enough to test it.

Usage: python c6_sed_check.py <cache_dir> <c3_archival_pm.json> <c5_kinematics.json> <out.json>
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import K, TARGETS, cached, datalab_sql, fnum, http, propagate, write_json  # noqa: E402

BASE = "https://www.astro.umontreal.ca/~bergeron/CoolingModels/Tables/Table_Mass_"
MASSES = [0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2]
COL = {"Teff": 0, "J_mko": 13, "H_mko": 14, "K_mko": 15, "W1": 16, "ps_g": 29, "ps_r": 30, "ps_i": 31, "ps_z": 32,
       "ps_y": 33, "G3": 37, "age": 48}
PS = ("g", "r", "i", "z", "y")
FLOOR = 0.03   # mag, added in quadrature: calibration and model uncertainty


def load_models(cache_dir):
    grids = {}
    for m in MASSES:
        text = cached(cache_dir, f"montreal:{m:.2f}", lambda: http(f"{BASE}{m:.2f}", timeout=60)).decode("latin-1")
        comp = None
        for line in text.splitlines():
            if "grid" in line:
                comp = "H" if "hydrogen" in line.lower() else "He"
                continue
            p = line.split()
            if comp is None or len(p) < 49 or not p[0].replace(".", "").isdigit():
                continue
            grids.setdefault((comp, m), []).append([float(x) for x in p[:49]])
    out = {}
    for key, rows in grids.items():
        a = np.array(rows)
        a = a[np.argsort(a[:, 0])]
        _, first = np.unique(a[:, 0], return_index=True)
        out[key] = a[first]
    return out


def fit_one(grid, mags, errs):
    """Best temperature and distance modulus for one mass and atmosphere."""
    teff = np.arange(3000.0, 8001.0, 10.0)
    teff = teff[(teff >= grid[:, 0].min()) & (teff <= grid[:, 0].max())]
    M = np.column_stack([np.interp(teff, grid[:, 0], grid[:, COL["ps_" + b]]) for b in PS])
    w = 1.0 / errs ** 2
    dm = np.sum((mags - M) * w, axis=1) / np.sum(w)
    chi2 = np.sum(((mags - M - dm[:, None]) ** 2) * w, axis=1)
    i = int(np.argmin(chi2))
    ok = chi2 <= chi2[i] + 1.0
    pred = {k: float(np.interp(teff[i], grid[:, 0], grid[:, COL[k]]) + dm[i]) for k in ("J_mko", "K_mko", "W1", "G3")}
    return {"teff": float(teff[i]), "teff_lo": float(teff[ok].min()), "teff_hi": float(teff[ok].max()),
            "dm": float(dm[i]), "dm_err": float(1 / math.sqrt(np.sum(w))), "chi2": float(chi2[i]),
            "age_gyr": float(np.interp(teff[i], grid[:, 0], grid[:, COL["age"]]) / 1e9), "pred": pred}


def mass_at_dm(fits, dm_target):
    """Mass at which the fitted distance modulus equals dm_target (heavier white dwarfs are smaller and nearer)."""
    ms = np.array(sorted(fits))
    dms = np.array([fits[m]["dm"] for m in ms])
    if dm_target > dms.max():
        return f"< {ms.min():.1f}"
    if dm_target < dms.min():
        return f"> {ms.max():.1f}"
    order = np.argsort(dms)
    return round(float(np.interp(dm_target, dms[order], ms[order])), 2)


def main():
    cache_dir, pm_path, kin_path, out_path = sys.argv[1:5]
    pm = json.load(open(pm_path))["stars"]
    kin = json.load(open(kin_path))["stars"]
    grids = load_models(cache_dir)
    out = {"models": "Montreal cooling sequences (Bedard et al. 2020), tables Table_Mass_0.40 ... 1.20, "
                     "pure-H and pure-He; magnitudes as tabulated (Pan-STARRS AB, J/K MKO Vega, W1 Vega)",
           "error_floor_mag": FLOOR, "stars": {}}
    for name, sid in TARGETS:
        s, k = pm[str(sid)], kin[str(sid)]
        ad = k["adopted"]
        phot = s["ps1_photometry_ab"]
        if any(b not in phot for b in PS):
            out["stars"][str(sid)] = {"name": name, "status": "not checked: missing Pan-STARRS bands"}
            continue
        mags = np.array([phot[b]["mag"] for b in PS])
        errs = np.array([math.hypot(phot[b]["err"], FLOOR) for b in PS])
        rec = {"name": name, "ps1_ab": phot, "fits": {}}
        dm_gaia = 5 * math.log10(1000.0 / ad["plx"]) - 5
        dm_lo = 5 * math.log10(1000.0 / (ad["plx"] + ad["plx_err"])) - 5
        dm_hi = 5 * math.log10(1000.0 / max(ad["plx"] - ad["plx_err"], 0.1)) - 5
        for comp in ("H", "He"):
            fits = {m: fit_one(grids[(comp, m)], mags, errs) for m in MASSES}
            f6 = fits[0.6]
            d6 = 10 ** (f6["dm"] / 5 + 1)
            dm_v = {v: 5 * math.log10(v / (K * ad["pm"]) * 1000.0) - 5 for v in (120.0, 150.0, 200.0)}
            m_gaia = mass_at_dm(fits, dm_gaia)
            best_m = min(MASSES, key=lambda m: abs(fits[m]["dm"] - dm_gaia))
            rec["fits"][comp] = {
                "teff_K_at_0.6Msun": f6["teff"], "teff_range_K": [f6["teff_lo"], f6["teff_hi"]],
                "chi2_at_0.6Msun_3dof": round(f6["chi2"], 2),
                "photometric_distance_pc_at_0.6Msun": round(d6, 1),
                "photometric_parallax_mas_at_0.6Msun": round(1000.0 / d6, 2),
                "photometric_distance_pc_at_0.5_and_0.8Msun": [round(10 ** (fits[0.5]["dm"] / 5 + 1), 1),
                                                               round(10 ** (fits[0.8]["dm"] / 5 + 1), 1)],
                "vtan_kms_at_photometric_distance_0.6Msun": round(K * ad["pm"] * d6 / 1000.0, 1),
                "vtan_kms_at_0.5_and_0.8Msun": [round(K * ad["pm"] * 10 ** (fits[0.5]["dm"] / 5 + 1) / 1000.0, 1),
                                                round(K * ad["pm"] * 10 ** (fits[0.8]["dm"] / 5 + 1) / 1000.0, 1)],
                "mass_implied_by_gaia_parallax_Msun": m_gaia,
                "mass_range_for_parallax_pm_1sigma_Msun": [mass_at_dm(fits, dm_hi), mass_at_dm(fits, dm_lo)],
                "mass_needed_for_vtan_200_150_120_Msun": [mass_at_dm(fits, dm_v[200.0]), mass_at_dm(fits, dm_v[150.0]),
                                                           mass_at_dm(fits, dm_v[120.0])],
                "cooling_age_Gyr_at_nearest_grid_mass": [best_m, round(fits[best_m]["age_gyr"], 1)],
                "predicted_at_nearest_grid_mass": {kk: round(v, 2) for kk, v in fits[best_m]["pred"].items()}}
        # the one infrared data set: VHS DR5 at the star's position on the VHS date
        try:
            r0, d0 = propagate(k["adopted"]["ra"], k["adopted"]["dec"], ad["pmra"], ad["pmdec"], 2017.5, 2013.5)
            rows = datalab_sql("SELECT ra2000,dec2000,jmjd,ksmjd,japermag3,japermag3err,ksapermag3,ksapermag3err,"
                               "hapermag3,hapermag3err,yapermag3,yapermag3err FROM vhs_dr5.vhs_cat_v3 WHERE "
                               f"q3c_radial_query(ra2000,dec2000,{r0:.7f},{d0:.7f},{(ad['pm'] * 4.5 / 1000 + 2) / 3600:.6f})",
                               cache_dir)
            on = [p for p in s.get("mean_position_points_on_track", []) if p["survey"] == "VHS"]
            vhs = None
            for r in rows:
                if on and fnum(r["japermag3"]) and fnum(r["japermag3"]) > 0:
                    vhs = {"J": fnum(r["japermag3"]), "J_err": fnum(r["japermag3err"]),
                           "Ks": fnum(r["ksapermag3"]) if (fnum(r["ksapermag3"]) or 0) > 0 else None,
                           "Ks_err": fnum(r["ksapermag3err"]) if (fnum(r["ksapermag3"]) or 0) > 0 else None,
                           "H": fnum(r["hapermag3"]) if (fnum(r["hapermag3"]) or 0) > 0 else None}
            rec["vhs_dr5_vega"] = vhs if vhs else "no VHS source on the star's track (outside VHS or undetected)"
            if vhs:
                for comp in ("H", "He"):
                    pj = rec["fits"][comp]["predicted_at_nearest_grid_mass"]["J_mko"]
                    rec["fits"][comp]["J_observed_minus_model_mag"] = round(vhs["J"] - pj, 2)
                    rec["fits"][comp]["J_observed_minus_model_sigma"] = round(
                        (vhs["J"] - pj) / math.hypot(vhs["J_err"], 0.06), 2)
        except Exception as e:
            rec["vhs_dr5_vega"] = f"not checked: {e}"
        out["stars"][str(sid)] = rec
        h = rec["fits"]["H"]
        print(name, "Teff(H)", h["teff_K_at_0.6Msun"], "d_phot(0.6)", h["photometric_distance_pc_at_0.6Msun"],
              "vs Gaia", round(1000 / ad["plx"], 1), "| mass from Gaia plx H/He:", h["mass_implied_by_gaia_parallax_Msun"],
              rec["fits"]["He"]["mass_implied_by_gaia_parallax_Msun"], "| mass for v=200/150/120:",
              h["mass_needed_for_vtan_200_150_120_Msun"], "| J obs-model sigma H/He:",
              h.get("J_observed_minus_model_sigma"), rec["fits"]["He"].get("J_observed_minus_model_sigma"),
              rec.get("vhs_dr5_vega"))
    write_json(out_path, out)


if __name__ == "__main__":
    main()
