"""Photometry, photosphere and WISE excess of the four stars and the control.

Gaia DR3 astrometry, GSP-Phot Teff, FLAME age and Bailer-Jones distance (Gaia archive); the AllWISE source nearest
the Gaia position moved to epoch 2010.5, within 3 arcsec (IRSA allwise_p3as_psd, with its 2MASS J and H).
Photosphere: Castelli-Kurucz solar-metallicity log g 4.5 models, interpolated linearly in Teff between the 250 K
grid models and scaled to 2MASS J and H only; WISE in-band flux densities through the Wright et al. (2010) responses;
W4 lowered by 4%, the midpoint of the 0-8% red-source calibration offset. Excess = measured / photosphere flux.
One blackbody through the W3 and W4 excess gives the dust temperature and L_dust / L_star. L_star from absolute G
against the Sun's 4.67; blackbody grain distance (278.3 K / T_dust)^2 sqrt(L_star) au. GALAH DR3 (VizieR
J/MNRAS/506/150), its chemical-clock ages (J/MNRAS/517/5325) and emission indices (J/MNRAS/500/4849) within 2 arcsec. AllWISE sources within 30 arcsec.

usage: python3 excess.py [RUN]    writes RUN/excess.json
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
from astropy.coordinates import SkyCoord
from astropy.io import fits

import inputs

OUT = inputs.run_dir()
H, C, K, SIG = 6.62607e-27, 2.99792458e10, 1.380649e-16, 5.670374e-5
WISE = {1: (3.3526, 309.540), 2: (4.6028, 171.787), 3: (11.5608, 31.674), 4: (22.0883, 8.363)}
TM = {"j": (1.235, 1594.0), "h": (1.662, 1024.0)}
GRID = np.arange(4500, 7001, 250)
W4_RED = 0.96
RSR = {b: np.loadtxt(inputs.rsr(OUT, b), comments="#")[:, :2].T for b in WISE}
COLS = ("designation, ra, dec, w1mpro, w1sigmpro, w1snr, w2mpro, w2sigmpro, w2snr, w3mpro, w3sigmpro, w3snr, w3rchi2, "
        "w4mpro, w4sigmpro, w4snr, w4rchi2, nb, na, cc_flags, ext_flg, w3nm, w3m, w4nm, w4m, j_m_2mass, j_msig_2mass, "
        "h_m_2mass, h_msig_2mass")


def model(teff):
    d = fits.getdata(inputs.ck(OUT, int(teff)))
    lam_a, flam = np.asarray(d["WAVELENGTH"], float), np.asarray(d["g45"], float)
    keep = (lam_a > 3000) & (flam > 0)
    lam, logf = lam_a[keep] / 1e4, np.log(flam[keep] * lam_a[keep] ** 2)
    return lam, lambda x: np.exp(np.interp(np.log(x), np.log(lam), logf))


def quoted(b, spec):
    lam, r = RSR[b]
    return np.trapezoid(spec(lam) * r / lam, lam) / np.trapezoid((lam / WISE[b][0]) ** 2 * r / lam, lam)


def bb(lam, t):
    nu = C / (lam * 1e-4)
    return 2 * H * nu ** 3 / C ** 2 / np.expm1(H * nu / (K * t)) * 1e23


rows = []
for teff in GRID:
    lam, f = model(teff)
    jh = np.sqrt(f(np.array([TM["j"][0]]))[0] * f(np.array([TM["h"][0]]))[0])
    nu = C / (lam * 1e-4)
    rows.append([f(np.array([TM["j"][0]]))[0] / jh, f(np.array([TM["h"][0]]))[0] / jh,
                 *[quoted(b, f) / jh for b in WISE], np.trapezoid((f(lam) * 1e-23)[::-1], nu[::-1]) / jh])
SYN = np.array(rows)
TEMPS = np.linspace(80, 2000, 1921)
Q3 = np.array([quoted(3, lambda x, t=t: bb(x, t)) for t in TEMPS])
Q4 = np.array([quoted(4, lambda x, t=t: bb(x, t)) for t in TEMPS])


def excess(teff, j, h, w):
    syn = np.array([np.interp(teff, GRID, SYN[:, k]) for k in range(SYN.shape[1])])
    scale = np.sqrt(TM["j"][1] * 10 ** (-0.4 * j) / syn[0] * TM["h"][1] * 10 ** (-0.4 * h) / syn[1])
    obs = np.array([WISE[b][1] * 10 ** (-0.4 * w[b - 1]) for b in WISE])
    obs[3] *= W4_RED
    pred = scale * syn[2:6]
    e3, e4 = obs[2] - pred[2], obs[3] - pred[3]
    td = float(np.interp(e4 / e3, (Q4 / Q3)[::-1], TEMPS[::-1])) if e3 > 0 and e4 > 0 else float("nan")
    omega = e3 / np.interp(td, TEMPS, Q3)
    return obs / pred, td, float(omega * SIG * td ** 4 / np.pi / (scale * syn[6])), scale, omega


def photosphere(teff, lam):
    i = min(max(int(np.searchsorted(GRID, teff)) - 1, 0), len(GRID) - 2)
    out = []
    for t in GRID[i:i + 2]:
        _, f = model(t)
        out.append(f(lam) / np.sqrt(f(np.array([TM["j"][0]]))[0] * f(np.array([TM["h"][0]]))[0]))
    a = (teff - GRID[i]) / (GRID[i + 1] - GRID[i])
    return (1 - a) * out[0] + a * out[1]


def sed(teff, w, scale, omega, td):
    """Measured / photosphere at J, H, W1-W4 (W4 lowered 4%) and the photosphere + blackbody model on a grid."""
    bands = [("J", TM["j"][0], TM["j"][1], "j_m_2mass", "j_msig_2mass"), ("H", TM["h"][0], TM["h"][1], "h_m_2mass",
             "h_msig_2mass")] + [(f"W{b}", WISE[b][0], WISE[b][1], f"w{b}mpro", f"w{b}sigmpro") for b in WISE]
    syn = np.array([np.interp(teff, GRID, SYN[:, k]) for k in range(SYN.shape[1])])
    pred = scale * np.concatenate([syn[:2], syn[2:6]])
    pts = []
    for (name, lam, zp, m, s), p in zip(bands, pred):
        f = zp * 10 ** (-0.4 * w[m]) * (W4_RED if name == "W4" else 1)
        pts.append({"band": name, "um": lam, "ratio": round(float(f / p), 4), "err": round(float(f / p * 0.921 * w[s]), 4)})
    lam = np.geomspace(1.0, 30.0, 80)
    curve = 1 + omega * bb(lam, td) / (scale * photosphere(teff, lam))
    return {"points": pts, "model_um": [round(float(x), 4) for x in lam], "model_ratio": [round(float(x), 4) for x in curve]}


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def galah(sid, ra, dec):
    galah = {}
    stars = inputs.vizier(OUT, f"galah_dr3_{sid}", "J/MNRAS/506/150/stars", ra, dec, 2,
                          ["GaiaEDR3", "Teff", "logg", "[Fe/H]", "Vbroad", "[Li/Fe]", "e_[Li/Fe]", "f_[Li/Fe]", "Flagsp"])
    if len(stars):
        s = stars[0]
        galah["dr3"] = {c: (str(s[c]) if c == "GaiaEDR3" else num(s[c])) for c in stars.colnames if c != "_r"}
        spect = inputs.vizier(OUT, f"galah_dr3_spect_{sid}", "J/MNRAS/506/150/spect", ra, dec, 2,
                              ["GaiaEDR3", "Age", "Mass"])
        galah["isochrone"] = {c: num(spect[0][c]) for c in ("Age", "Mass")} if len(spect) else None
        clock = inputs.vizier(OUT, f"galah_clock_{sid}", "J/MNRAS/517/5325/table", ra, dec, 2,
                              ["GALAH", "Age", "e_Age"])
        galah["chemical_clock"] = {c: num(clock[0][c]) for c in ("Age", "e_Age")} if len(clock) else None
        emi = inputs.vizier(OUT, f"galah_emission_{sid}", "J/MNRAS/500/4849/emigalah", ra, dec, 2,
                            ["GaiaDR2", "EWHa", "Emiss", "Flag"])
        galah["emission"] = {c: num(emi[0][c]) for c in ("EWHa", "Emiss", "Flag")} if len(emi) else None
    return galah or None


ids = list(inputs.STARS) + list(inputs.CONTROL)
gaia = {r["source_id"]: r for r in inputs.tap(OUT, "gaia_dr3", inputs.GAIA_TAP, (
    "SELECT g.source_id, g.ra, g.dec, g.pmra, g.pmdec, g.parallax, g.parallax_error, g.phot_g_mean_mag, g.bp_rp, "
    "g.ruwe, g.teff_gspphot, g.logg_gspphot, a.age_flame, a.age_flame_lower, a.age_flame_upper, a.mass_flame, d.r_med_geo, "
    "d.r_lo_geo, d.r_hi_geo, r.best_rotation_period, r.best_rotation_period_error FROM gaiadr3.gaia_source AS g "
    "LEFT OUTER JOIN gaiadr3.astrophysical_parameters AS a ON a.source_id = g.source_id "
    "LEFT OUTER JOIN external.gaiaedr3_distance AS d ON d.source_id = g.source_id "
    "LEFT OUTER JOIN gaiadr3.vari_rotation_modulation AS r ON r.source_id = g.source_id "
    f"WHERE g.source_id IN ({', '.join(ids)})"))}

result = {}
for sid in ids:
    meta = {**inputs.STARS, **inputs.CONTROL}[sid]
    g = gaia[sid]
    ra, dec = float(g["ra"]), float(g["dec"])
    dt = 2010.5 - 2016.0
    ra10 = ra + float(g["pmra"]) * dt / 3.6e6 / np.cos(np.radians(dec))
    de10 = dec + float(g["pmdec"]) * dt / 3.6e6
    cone = inputs.tap(OUT, f"allwise_{sid}", inputs.IRSA_TAP, (
        f"SELECT {COLS} FROM allwise_p3as_psd WHERE CONTAINS(POINT('ICRS', ra, dec), "
        f"CIRCLE('ICRS', {ra10:.7f}, {de10:.7f}, {3 / 3600:.7f})) = 1"))
    sep = [np.hypot((float(r["ra"]) - ra10) * np.cos(np.radians(de10)), float(r["dec"]) - de10) * 3600 for r in cone]
    w = cone[int(np.argmin(sep))]
    if meta["allwise"] and w["designation"].strip() != meta["allwise"]:
        raise SystemExit(f"{sid}: nearest AllWISE source {w['designation']} is not {meta['allwise']}")
    mags = np.array([float(w[f"w{b}mpro"]) for b in WISE])
    teff = float(g["teff_gspphot"])
    x, td, ld, scale, omega = excess(teff, float(w["j_m_2mass"]), float(w["h_m_2mass"]), mags)
    abs_g = float(g["phot_g_mean_mag"]) + 5 * np.log10(float(g["parallax"])) - 10
    lum = 10 ** (-0.4 * (abs_g - 4.67))
    e = {"label": meta["label"], "role": "control" if sid in inputs.CONTROL else "target",
         "gaia_dr3": {k: num(v) for k, v in g.items() if k != "source_id"},
         "allwise": {k: (v.strip() if k in ("designation", "cc_flags") else num(v)) for k, v in w.items()},
         "allwise_sep_arcsec": round(float(min(sep)), 3), "teff_k": teff,
         "excess": [round(float(v), 3) for v in x], "t_dust_k": round(td, 1), "l_dust_over_l_star": round(ld, 5),
         "abs_g": round(abs_g, 3), "l_star_lsun": round(lum, 3),
         "r_blackbody_au": round((278.3 / td) ** 2 * lum ** 0.5, 3) if np.isfinite(td) else None}
    if sid in inputs.STARS:
        e["sed"] = sed(teff, {k: float(v) for k, v in w.items() if k not in ("designation", "cc_flags")}, scale, omega, td)
        near = inputs.allwise(OUT, f"neighbours_{sid}", float(w["ra"]), float(w["dec"]), 30 / 3600,
                              "designation, ra, dec, w1mpro, w3mpro, w3snr, w4mpro, w4snr, ext_flg, cc_flags")
        here = SkyCoord(float(w["ra"]), float(w["dec"]), unit="deg")
        e["allwise_within_30as"] = [
            {"designation": r["designation"].strip(), "sep_arcsec": round(float(here.separation(c).arcsec), 1),
             "pa_deg": round(float(here.position_angle(c).deg), 0), "w1": r["w1mpro"], "w3": r["w3mpro"],
             "w3snr": r["w3snr"], "w4": r["w4mpro"], "w4snr": r["w4snr"], "ext_flg": r["ext_flg"]}
            for r, c in ((r, SkyCoord(r["ra"], r["dec"], unit="deg")) for r in near)
            if here.separation(c).arcsec > 1]
        try:
            e["galah"] = galah(sid, ra, dec)
        except RuntimeError as exc:
            e["galah"] = {"unavailable": str(exc)[:600]}
    result[sid] = e
    print(sid, meta["label"], w["designation"], "excess", e["excess"], "Td", e["t_dust_k"], "Ld/L*",
          e["l_dust_over_l_star"], "L*", e["l_star_lsun"], "r_bb", e["r_blackbody_au"], flush=True)
(OUT / "excess.json").write_text(json.dumps(result, indent=1))
