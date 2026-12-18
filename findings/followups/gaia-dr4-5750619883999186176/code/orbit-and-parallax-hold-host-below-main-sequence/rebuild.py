#!/usr/bin/env python3
"""Rebuild the tables that audit.py reads (network: ESA Gaia archive, MAST; optional albireo step).

    python3 rebuild.py gaia      catalogue rows -> catalog.csv; DataLink epoch astrometry -> transits.csv,
                                 epoch RVs -> rv_epochs.csv, epoch photometry -> gaia_phot.csv; field samples ->
                                 field_cmd.csv, field_ipd.csv, field_rverr.csv
    python3 rebuild.py tess      TESS QLP and TESS-SPOC light curves (MAST) -> tess_summary.csv
    ALBIREO_REPO=... python3 rebuild.py albireo
                                 albireo per-transit velocities -> rv_epochs.csv (columns rv_albireo, ...);
                                 rest-frame RVS stacks of the target and four field G dwarfs with DR4 vbroad,
                                 and their rotational-broadening fits -> rvs_stack.csv, broadening.csv

Needs numpy, scipy (and astropy for the tess step). The albireo step needs albireo (T. Jayasinghe's spectral
code; commit 02dd285) and its cached BOSZ 2024 R=50000 node (6000, 4.0, 0.0).
"""
import csv
import io
import json
import math
import os
import sys
import time
import urllib.parse
import urllib.request
import zipfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SID = 5750619883999186176
RA, DEC = 131.98480230226616, -8.95058008929725
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
DATALINK = "https://gea.esac.esa.int/data-server/data"
MAST = "https://mast.stsci.edu/api/v0/invoke"
T0 = -2739.375                       # days from J2017.5 = Gaia time (BJD - 2455197.5) + T0
CONTROLS = {3065219241764738304: 5.28, 5761011299673913216: 9.77, 5735206719546742400: 26.35, 5754011877371021952: 54.46}


def tap(q, tries=6):
    body = urllib.parse.urlencode(dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q)).encode()
    for a in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(TAP, data=body), timeout=600) as r:
                return list(csv.DictReader(io.StringIO(r.read().decode())))
        except Exception as exc:  # noqa: BLE001
            print(f"TAP try {a + 1}: {exc}", file=sys.stderr)
            time.sleep(5 * 2 ** a)
    raise RuntimeError(q)


def datalink(rtype, sid=SID):
    body = urllib.parse.urlencode(dict(VALID_DATA="false", ID=str(sid), RELEASE="Gaia DR4", FORMAT="csv", DATA_STRUCTURE="DATAMODEL_STANDARD",
                                       RETRIEVAL_TYPE=rtype, USE_ZIP_ALWAYS="true")).encode()
    for a in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(DATALINK, data=body), timeout=900) as r:
                z = zipfile.ZipFile(io.BytesIO(r.read()))
            name = [n for n in z.namelist() if n.endswith(".csv")][0]
            return list(csv.DictReader(ln for ln in z.read(name).decode().splitlines() if not ln.startswith("#")))
        except Exception as exc:  # noqa: BLE001
            print(f"DataLink {rtype} try {a + 1}: {exc}", file=sys.stderr)
            time.sleep(30 * 2 ** a)
    raise RuntimeError(rtype)


def write(name, rows, fields):
    with open(os.path.join(HERE, name), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print("wrote", name, len(rows), "rows", flush=True)


CATALOG = {
    "gaiadr4.nss_two_body_orbit": "solution_type original_solution_types significance gof efficiency flags parallax parallax_error period period_error "
                                  "t_periastron eccentricity inclination arg_periastron pos_ascending_node semi_major_axis semi_major_axis_error "
                                  "semi_amplitude_primary semi_amplitude_primary_error center_of_mass_velocity rv_n_obs_primary rv_n_good_obs_primary",
    "gaiadr4.nss_masses": "m1 m1_lower m1_upper m2 m2_lower m2_upper fluxratio fluxratio_lower fluxratio_upper m1_ref",
    "gaiadr4.gaia_source": "phot_g_mean_mag bp_rp tentative_parallax_bias teff logg mh ag ebpminrp distance_gspphot phot_variable_best_class",
    "gaiadr4.all_source_astrometry": "parallax parallax_error pmra pmdec ruwe ipd_gof_harmonic_amplitude ipd_frac_multi_peak astrometric_matched_transits",
    "gaiadr4.all_source_rvs": "grvs_mag rv_nb_transits rv_nb_deblended_transits rv_mean_of_errors scan_angle_signal_significance scan_angle_signal_amplitude "
                              "rv_template_teff rv_template_logg rv_template_fe_h",
    "gaiadr4.spurious_signal": "astro_scanangle_ampl35_over_error astro_scanangle_sig35 astro_circ_freq phot_g_scanangle_sig24",
    "gaiadr4.ap_xp": "teff_gspphot logg_gspphot mh_gspphot absmag_g_gspphot distance_gspphot mass_flame lum_flame radius_flame",
    "gaiadr4.ap_rvs": "teff_gspspec_calib logg_gspspec_calib mh_gspspec_calib mass_flame_spec lum_flame_spec radius_flame_spec",
    "gaiadr3.gaia_source": "parallax parallax_error pmra pmdec ruwe ipd_gof_harmonic_amplitude",
    "gaiadr3.astrophysical_parameters": "teff_gspphot mh_gspphot distance_gspphot mh_gspspec",
    "gaiadr2.gaia_source": "parallax parallax_error pmra pmdec",
}


def _arr(cell):
    s = str(cell).strip().strip("()")
    if s == "":
        return np.full(10, np.nan)
    return np.array([np.nan if x.strip() in ("", "null", "NaN", "nan") else (1.0 if x.strip() == "true" else 0.0 if x.strip() == "false" else float(x))
                     for x in s.split(",")])


def transits(rows):
    """AF CCDs used by AGIS -> one along-scan point per transit (inverse-variance means; the sky mapper is never used;
    CCDs > 1060.74 mas from the transit median are dropped). t in days from J2017.5 (TCB, barycentric)."""
    out = []
    for r in rows:
        w, e, tt = _arr(r["centroid_pos_al"]), _arr(r["centroid_pos_error_al"]), _arr(r["obs_time_tcb"])
        psi, used, cf = _arr(r["scan_pos_angle"]), _arr(r["used_by_agis_al"]) > 0.5, np.nan_to_num(_arr(r["colour_factor_al"]))
        ok = used & np.isfinite(w) & np.isfinite(e) & (e > 0) & np.isfinite(tt)
        ok[0] = False
        if not ok.any():
            continue
        ok &= np.abs(w - np.median(w[ok])) <= 1060.74
        iv = np.where(ok, 1.0 / e ** 2, 0.0)
        siv = iv.sum()
        wm = lambda x: float(np.sum(np.where(ok, x, 0.0) * iv) / siv)  # noqa: E731
        t_ref = np.nanmin(np.where(ok, tt, np.nan))
        rad = np.radians(psi)
        out.append(dict(transit_id=r["transit_id"], t=f"{T0 + (t_ref + wm(tt - t_ref) + float(r['obs_time_bary_corr'] or 0.0)) / 86400e9:.8f}",
                        psi=f"{math.degrees(math.atan2(wm(np.sin(rad)), wm(np.cos(rad)))):.6f}", pf=r["parallax_factor_al"],
                        w=f"{wm(w):.6f}", s=f"{1 / math.sqrt(siv):.6f}", cf=f"{wm(cf):.6f}", n=int(ok.sum())))
    out.sort(key=lambda d: float(d["t"]))
    return out


def step_gaia():
    rows = []
    for table, cols in CATALOG.items():
        r = tap(f"SELECT {', '.join(cols.split())} FROM {table} WHERE source_id = {SID}")
        if r:
            rows += [dict(table=table, column=k, value=r[0][k]) for k in cols.split()]
    write("catalog.csv", rows, ["table", "column", "value"])
    write("transits.csv", transits(datalink("EPOCH_ASTROMETRY")), ["transit_id", "t", "psi", "pf", "w", "s", "cf", "n"])
    rv = [r for r in datalink("EPOCH_PARAMETERS_RVS_SINGLE") if r["rv_validity_flag"] == "true" and r["radial_velocity"] not in ("", "NaN")]
    old = {}
    p = os.path.join(HERE, "rv_epochs.csv")
    if os.path.exists(p):
        old = {r["transit_id"]: r for r in csv.DictReader(open(p))}
    out = []
    for r in sorted(rv, key=lambda r: float(r["obs_time_rv"])):
        o = old.get(r["transit_id"], {})
        out.append(dict(transit_id=r["transit_id"], t=f"{float(r['obs_time_rv']) + T0:.6f}", rv_dr4=r["radial_velocity"], rv_dr4_err=r["radial_velocity_error"],
                        outlier_prob=r["rv_outlier_probability"], **{k: o.get(k, "") for k in ("rv_albireo", "rv_albireo_err", "deblended_ccds", "fov")}))
    write("rv_epochs.csv", out, ["transit_id", "t", "rv_dr4", "rv_dr4_err", "outlier_prob", "rv_albireo", "rv_albireo_err", "deblended_ccds", "fov"])
    ph = [r for r in datalink("EPOCH_PHOTOMETRY") if r["g_mag"] not in ("", "NaN")]
    write("gaia_phot.csv", [dict(t=f"{float(r['g_obs_time']) + T0:.6f}", g_mag=r["g_mag"], g_flux=r["g_flux"], g_flux_error=r["g_flux_error"]) for r in ph],
          ["t", "g_mag", "g_flux", "g_flux_error"])
    cone = f"1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {RA}, {DEC}, {{r}}))"
    write("field_cmd.csv", tap("SELECT source_id, phot_g_mean_mag, bp_rp, parallax, ag, ebpminrp, mh FROM gaiadr4.gaia_source WHERE "
                               + cone.format(r=6) + " AND parallax > 2 AND parallax_over_error > 50 AND ruwe < 1.2 AND bp_rp BETWEEN 0.55 AND 1.0"),
          ["source_id", "phot_g_mean_mag", "bp_rp", "parallax", "ag", "ebpminrp", "mh"])
    write("field_ipd.csv", tap("SELECT source_id, phot_g_mean_mag, ruwe, ipd_gof_harmonic_amplitude FROM gaiadr4.gaia_source WHERE "
                               + cone.format(r=3) + " AND phot_g_mean_mag BETWEEN 12 AND 13.5"), ["source_id", "phot_g_mean_mag", "ruwe", "ipd_gof_harmonic_amplitude"])
    # field stars like the host in G_RVS and colour (two steps: a join across the cone times out on the archive)
    g = {r["source_id"]: r for r in tap("SELECT source_id, bp_rp, grvs_mag FROM gaiadr4.gaia_source WHERE " + cone.format(r=6)
                                        + " AND grvs_mag BETWEEN 11.9 AND 12.15 AND bp_rp BETWEEN 0.70 AND 0.82 AND rv_nb_transits >= 20")}
    ids = list(g)
    out = []
    for i in range(0, len(ids), 400):
        out += tap("SELECT source_id, rv_mean_of_errors FROM gaiadr4.all_source_rvs WHERE source_id IN (" + ",".join(ids[i:i + 400]) + ")")
    write("field_rverr.csv", [dict(source_id=r["source_id"], grvs_mag=g[r["source_id"]]["grvs_mag"], rv_mean_of_errors=r["rv_mean_of_errors"],
                                   bp_rp=g[r["source_id"]]["bp_rp"]) for r in out if r["rv_mean_of_errors"] not in ("", None)],
          ["source_id", "grvs_mag", "rv_mean_of_errors", "bp_rp"])
    step_controls()


def step_controls():
    """The four line-width control dwarfs, picked by hand from nearby field stars with RUWE < 1.2, BP-RP 0.68-0.82 and a
    DR4 vbroad (which needs G_RVS <= 11): the faintest such stars (G_RVS 11.0, closest to the host's 12.0), spanning
    vbroad 5-55 km/s."""
    write("controls.csv", tap("SELECT g.source_id, g.phot_g_mean_mag, g.bp_rp, g.ruwe, r.grvs_mag, r.vbroad, r.vbroad_error, r.rv_nb_transits "
                              "FROM gaiadr4.gaia_source AS g JOIN gaiadr4.all_source_rvs AS r ON r.source_id = g.source_id WHERE g.source_id IN ("
                              + ",".join(str(k) for k in CONTROLS) + ")"),
          ["source_id", "phot_g_mean_mag", "bp_rp", "ruwe", "grvs_mag", "vbroad", "vbroad_error", "rv_nb_transits"])


def step_tess():
    from astropy.io import fits
    from astropy.timeseries import LombScargle
    from scipy.ndimage import median_filter

    def mast(req):
        body = urllib.parse.urlencode({"request": json.dumps(req)}).encode()
        with urllib.request.urlopen(urllib.request.Request(MAST, data=body, headers={"Content-type": "application/x-www-form-urlencoded"}), timeout=300) as r:
            return json.loads(r.read().decode())

    obs = [o for o in mast({"service": "Mast.Caom.Cone", "params": {"ra": RA, "dec": DEC, "radius": 0.003}, "format": "json", "pagesize": 2000})["data"]
           if o.get("dataproduct_type") == "timeseries" and o.get("provenance_name") in ("QLP", "TESS-SPOC")]
    rows = []
    for o in sorted(obs, key=lambda o: (o["provenance_name"], int(o["sequence_number"]))):
        for p in mast({"service": "Mast.Caom.Products", "params": {"obsid": o["obsid"]}, "format": "json", "pagesize": 100})["data"]:
            fn = p["productFilename"]
            if not (fn.endswith(".fits") and ("llc" in fn or fn.endswith("lc.fits"))):
                continue
            url = "https://mast.stsci.edu/api/v0.1/Download/file?uri=" + urllib.parse.quote(p["dataURI"])
            with urllib.request.urlopen(url, timeout=600) as r:
                d = fits.open(io.BytesIO(r.read()))[1].data
            col = "PDCSAP_FLUX" if o["provenance_name"] == "TESS-SPOC" else "SAP_FLUX"
            t, y, q = np.asarray(d["TIME"], float), np.asarray(d[col], float), np.asarray(d["QUALITY"], int)
            ok = np.isfinite(t) & np.isfinite(y) & (q == 0)
            t, y = t[ok], y[ok] / np.nanmedian(y[ok])
            if o["provenance_name"] == "QLP":            # QLP SAP: remove trends longer than 3 d with a running median
                y = y / median_filter(y, size=int(round(3.0 / np.median(np.diff(t)))) | 1, mode="nearest")
            fr = np.linspace(1 / 3.0, 1 / 0.3, 20000)
            ls = LombScargle(t, y)
            pw = ls.power(fr)
            k = int(np.argmax(pw))
            rows.append(dict(sector=o["sequence_number"], pipeline=o["provenance_name"], flux=col, n=len(t), best_period_d=f"{1 / fr[k]:.4f}",
                             semi_amplitude_ppt=f"{0.5 * np.ptp(ls.model(t, fr[k])) * 1e3:.3f}", power=f"{pw[k]:.4f}",
                             p2p_rms_ppt=f"{np.std(np.diff(y)) / math.sqrt(2) * 1e3:.3f}"))
            print(rows[-1], flush=True)
    write("tess_summary.csv", rows, ["sector", "pipeline", "flux", "n", "best_period_d", "semi_amplitude_ppt", "power", "p2p_rms_ppt"])


def step_albireo():
    R = os.environ["ALBIREO_REPO"]
    sys.path[:0] = [os.path.join(R, "src"), os.path.join(R, "scripts")]
    from pathlib import Path

    import albireo.gaia_dr4 as g4
    import gaia_dr4_rv_quality as rvq
    from albireo.operators import _rotational_kernel_numpy
    rvq.WORK = Path(R) / ".cache" / "gaia_dr4_rv_quality"
    C = 299792.458
    NODE = (6000, 4.0, 0.0)
    lam = np.exp(np.arange(np.log(8470.0), np.log(8690.0), 2.0 / C))
    tg = rvq.template_grid()
    xt = tg.x0 + tg.dx * np.arange(tg.n)
    lsf = g4.default_lsf_sigma_kms()

    def template(vs):
        d = rvq.node_deviation(NODE)
        if vs > 0.5:
            d = np.convolve(d, _rotational_kernel_numpy(vs / rvq.TEMPLATE_DV_KMS, epsilon=0.6), mode="same")
        h = int(np.ceil(4 * math.sqrt(lsf ** 2 - rvq.BOSZ_SIGMA_KMS ** 2) / rvq.TEMPLATE_DV_KMS))
        u = np.arange(-h, h + 1) * rvq.TEMPLATE_DV_KMS
        k = np.exp(-0.5 * (u / math.sqrt(lsf ** 2 - rvq.BOSZ_SIGMA_KMS ** 2)) ** 2)
        return np.convolve(d, k / k.sum(), mode="same")

    def stack(sid):
        g4.prefetch([sid], double=False)
        sp = g4.fetch_gaia_dr4(sid, double=False).spectra
        m = rvq.measure_source(sid, NODE, spectra=sp, self_template=False)
        ix = {int(t): k for k, t in enumerate(sp.transit_id)}
        num, den, n = np.zeros_like(lam), np.zeros_like(lam), 0
        for k, tid in enumerate(np.asarray(m["transit_id"]).astype(np.int64)):
            j, v = ix[int(tid)], float(m["t_velocity"][k])
            if not np.isfinite(v) or sp.deblended_ccds[j] > 0:
                continue
            w = np.asarray(sp.wave[j] if np.ndim(sp.wave) == 2 else sp.wave, float)
            f, e = np.asarray(sp.flux[j], float), np.asarray(sp.flux_error[j], float)
            ok = np.isfinite(f) & np.isfinite(e) & (e > 0)
            fi = np.interp(lam, w[ok] / (1 + v / C), f[ok], left=np.nan, right=np.nan)
            iv = np.interp(lam, w[ok] / (1 + v / C), 1 / e[ok] ** 2, left=0, right=0)
            g = np.isfinite(fi)
            num[g] += fi[g] * iv[g]
            den[g] += iv[g]
            n += 1
        return m, sp, num / np.where(den > 0, den, np.nan), 1 / np.sqrt(np.where(den > 0, den, np.nan)), n

    def broadening(stk, err):
        mf = np.isfinite(stk) & (lam > 8480) & (lam < 8680)
        out = []
        for vs in (0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 80, 90):
            T0_ = template(vs)
            best = None
            for v0 in np.arange(-8, 8.01, 0.5):
                T = np.interp(np.log(lam) - np.log(1 + v0 / C), xt, T0_)
                A = np.column_stack([np.ones_like(T), (lam - 8580) / 110, T])[mf]
                wg = 1 / err[mf] ** 2
                q = np.linalg.solve(A.T @ (A * wg[:, None]), A.T @ (wg * stk[mf]))
                c2 = float(np.sum((stk[mf] - A @ q) ** 2 * wg))
                best = c2 if best is None else min(best, c2)
            out.append((vs, best))
        return out

    m, sp, stk, err, n = stack(SID)
    p = os.path.join(HERE, "rv_epochs.csv")
    rows = list(csv.DictReader(open(p)))
    ix = {int(t): k for k, t in enumerate(np.asarray(m["transit_id"]).astype(np.int64))}
    si = {int(t): k for k, t in enumerate(sp.transit_id)}
    for r in rows:
        k = ix[int(r["transit_id"])]
        r.update(rv_albireo=f"{float(m['t_velocity'][k]):.4f}", rv_albireo_err=f"{float(m['t_sigma'][k]):.4f}",
                 deblended_ccds=int(sp.deblended_ccds[si[int(r['transit_id'])]]), fov=int(sp.fov[si[int(r['transit_id'])]]))
    write("rv_epochs.csv", rows, list(rows[0]))
    write("rvs_stack.csv", [dict(wavelength_vacuum_A=f"{a:.4f}", flux=f"{b:.6f}", err=f"{c:.6f}") for a, b, c in zip(lam, stk, err) if np.isfinite(b)],
          ["wavelength_vacuum_A", "flux", "err"])
    br = [dict(source_id=SID, dr4_vbroad="", n_transits=n, vsini=vs, chi2=f"{c2:.3f}") for vs, c2 in broadening(stk, err)]
    for sid, vb in CONTROLS.items():
        _, _, s2, e2, n2 = stack(sid)
        br += [dict(source_id=sid, dr4_vbroad=vb, n_transits=n2, vsini=vs, chi2=f"{c2:.3f}") for vs, c2 in broadening(s2, e2)]
    write("broadening.csv", br, ["source_id", "dr4_vbroad", "n_transits", "vsini", "chi2"])


if __name__ == "__main__":
    for st in sys.argv[1:] or ["gaia", "tess"]:
        {"gaia": step_gaia, "controls": step_controls, "tess": step_tess, "albireo": step_albireo}[st]()
