#!/usr/bin/env python3
"""Hidden-companion check for a Gaia DR4 single-lined binary: does the TESS light curve show the
ellipsoidal (egg-shape) signal in step with Gaia's orbit, and how heavy must the unseen companion be?

Usage: python3 analyze.py SOURCE_ID TIC [cache_dir]
  e.g. python3 analyze.py 948585824160038912 9961832
       python3 analyze.py 6081751760764752640 245342563   # Gaia BH4, the control
Needs numpy, astropy, astroquery, scipy. Writes results_<TIC>.json next to this script.

Phase convention: Gaia DR4 t_periastron is counted from J2017.5 (BJD 2457936.875 = BTJD 936.875); this was
checked on Gaia BH4, whose ellipsoidal minima and Doppler-beaming maximum land where expected only with it.
For a near-circular orbit the companion is at conjunction when nu + omega = 90 or 270 deg; phase 0 and 0.5
in the output are those two conjunctions, so an ellipsoidal star is faintest at phase 0 and 0.5.
"""
import json, os, sys, urllib.parse, urllib.request, warnings
import numpy as np
from astropy.io import fits
from astroquery.mast import Observations
from scipy.optimize import brentq

warnings.filterwarnings("ignore")
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
REF_BTJD = 936.875  # J2017.5


def tap(q):
    data = urllib.parse.urlencode(dict(REQUEST="doQuery", LANG="ADQL", FORMAT="json", QUERY=q)).encode()
    r = json.load(urllib.request.urlopen(TAP, data, timeout=300))
    cols = [c["name"] for c in r["metadata"]]
    return [dict(zip(cols, row)) for row in r["data"]]


def teff_ms_mass(teff):
    T = [2800, 3100, 3400, 3600, 3850, 4100, 4400, 4700, 5000, 5300, 5600, 5800, 6000, 6300, 6600, 7000, 7500, 8000]
    M = [0.10, 0.16, 0.30, 0.45, 0.58, 0.66, 0.72, 0.77, 0.82, 0.88, 0.96, 1.02, 1.10, 1.21, 1.32, 1.53, 1.76, 1.95]
    return float(np.interp(teff, T, M))


def main():
    sid, tic = sys.argv[1], sys.argv[2]
    cache = sys.argv[3] if len(sys.argv) > 3 else "tess_cache"
    o = tap(f"SELECT * FROM gaiadr4.nss_two_body_orbit WHERE source_id={sid}")[0]
    g = tap(f"SELECT ra, dec, phot_g_mean_mag, bp_rp, parallax, parallax_error, ruwe, teff, logg, ag FROM gaiadr4.gaia_source WHERE source_id={sid}")[0]
    P, e, K, w = o["period"], o["eccentricity"], o["semi_amplitude_primary"], np.radians(o["arg_periastron"])
    tp = REF_BTJD + o["t_periastron"]
    fm = 1.0361e-7 * (1 - e * e) ** 1.5 * K ** 3 * P

    # visible-star mass and radius: main-sequence Teff-mass relation if logg >= 3.8, else logg + radius
    MG = g["phot_g_mean_mag"] + 5 * np.log10(g["parallax"] / 100) - (g["ag"] or 0)
    x = np.log10(g["teff"]) - 4
    BC = -8.499 * x**4 + 13.421 * x**3 - 8.131 * x**2 - 3.901 * x - 0.438
    R = float(np.sqrt(10 ** (-0.4 * (MG + BC - 4.74))) * (5772 / g["teff"]) ** 2)
    M1 = teff_ms_mass(g["teff"]) if g["logg"] >= 3.8 else float(np.clip(10 ** (g["logg"] - 4.438) * R**2, 0.6, 4))
    M2 = brentq(lambda m: m**3 / (M1 + m) ** 2 - fm, 1e-3, 200)
    a = ((M1 + M2) * (P / 365.25) ** 2) ** (1 / 3) * 215.03

    obs = Observations.query_criteria(target_name=tic, obs_collection=["TESS", "HLSP"], dataproduct_type="timeseries")
    for prov in ["SPOC", "TESS-SPOC", "QLP"]:
        sel = obs[obs["provenance_name"] == prov]
        if len(sel):
            break
    prods = Observations.get_product_list(sel)
    prods = prods[[str(f).endswith(("_lc.fits", "_llc.fits")) and "fast" not in str(f) for f in prods["productFilename"]]]
    files = Observations.download_products(prods, download_dir=cache, cache=True)["Local Path"]

    sectors, allp, allf = [], [], []
    for p in sorted(files):
        with fits.open(p) as h:
            d = h[1].data
            fc = "PDCSAP_FLUX" if "PDCSAP_FLUX" in d.columns.names else "SAP_FLUX"  # QLP's KSPSAP flattens multi-day signals
            m = np.isfinite(d["TIME"]) & np.isfinite(d[fc]) & (d["QUALITY"] == 0)
            t = np.array(d["TIME"][m], float); f = np.array(d[fc][m], float); f = f / np.median(f)
            th = 2 * np.pi * (t - tp) / P + w  # circular approximation (e < 0.1 here)
            A = np.vstack([np.ones_like(t), np.cos(2 * th), np.sin(2 * th), -np.cos(th), np.sin(th), t - t.mean()]).T
            c, *_ = np.linalg.lstsq(A, f, rcond=None)
            res = f - A @ c
            sectors.append(dict(sector=int(h[0].header["SECTOR"]), product=prov, n=int(m.sum()),
                                ellipsoidal_ppt=round(float(c[1]) * 1e3, 2), ellipsoidal_quadrature_ppt=round(float(c[2]) * 1e3, 2),
                                beaming_ppt=round(float(c[3]) * 1e3, 2), rms_ppt=round(float(np.std(res)) * 1e3, 2)))
            allp.append(((th - np.pi / 2) / (2 * np.pi)) % 1)
            allf.append(f - c[5] * (t - t.mean()))
    ph, fl = np.concatenate(allp), np.concatenate(allf)
    edges = np.linspace(0, 1, 101)
    k = np.digitize(ph, edges) - 1
    fold = [[round(float((edges[i] + edges[i + 1]) / 2), 3), round(float((np.median(fl[k == i]) - 1) * 1e3), 2),
             round(float(1.2533 * np.std(fl[k == i]) / np.sqrt((k == i).sum()) * 1e3), 2)] for i in range(100) if (k == i).sum() > 5]
    ell = [s["ellipsoidal_ppt"] for s in sectors]
    out = dict(
        gaia_dr4_source_id=sid, tic=tic, gaia_orbit={kk: o[kk] for kk in ["solution_type", "period", "period_error", "eccentricity",
            "eccentricity_error", "semi_amplitude_primary", "semi_amplitude_primary_error", "center_of_mass_velocity", "t_periastron",
            "t_periastron_error", "arg_periastron", "significance", "gof", "rv_n_good_obs_primary", "flags"]},
        gaia_source=g, mass_function=round(fm, 4), absolute_G=round(float(MG), 2), radius_rsun=round(R, 2), star_mass=round(M1, 2),
        companion_min_mass=round(M2, 2), a_rsun=round(a, 1), r_over_a=round(R / a, 3),
        predicted_ellipsoidal_ppt_edge_on=round(1.2 * (M2 / M1) * (R / a) ** 3 * 1e3, 1),
        predicted_beaming_ppt=round(4 * 0.9 * K / 299792.458 * 1e3, 2),
        sectors=sectors, ellipsoidal_mean_ppt=round(float(np.mean(ell)), 2), ellipsoidal_sector_std_ppt=round(float(np.std(ell)), 2),
        fold_conjunction_phase=fold,
    )
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), f"results_{tic}.json")
    json.dump(out, open(path, "w"), indent=1, default=float)
    print(json.dumps({kk: v for kk, v in out.items() if kk != "fold_conjunction_phase"}, indent=1, default=float))


if __name__ == "__main__":
    main()
