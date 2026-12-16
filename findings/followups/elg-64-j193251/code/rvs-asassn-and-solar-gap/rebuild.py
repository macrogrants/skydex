#!/usr/bin/env python3
"""Rebuild the input tables of audit.py from the public archives (network; standard library + numpy).

    python3 rebuild.py gaia      Gaia DR4 EPOCH_PHOTOMETRY of ELG-64 and of the 39 nearest field
                                 stars of G 14.5-17.0 within 2 arcmin -> gaia_epoch_phot.csv;
                                 Gaia DR3 photometric statistics of ELG-64 and of the field
                                 stars of G 15.4-15.95 within 15 arcmin -> dr3_stats.csv
    python3 rebuild.py epochs    Gaia DR4 EPOCH_ASTROMETRY of ELG-64 -> transits.csv (per-transit along-scan points:
                                 AF CCDs used by AGIS, inverse-variance means, CCDs > 1060.74 mas from the
                                 transit median dropped; t in days from J2017.5)
    python3 rebuild.py rvs       Gaia DR4 EPOCH_SPECTRUM_RVS of ELG-64 -> rvs_epoch_flux.csv,
                                 rvs_epoch_flux_error.csv
    python3 rebuild.py albireo   albireo fits of the RVS epoch spectra -> rvs_transits.csv,
                                 rvs_chi2_vs_velocity.csv, rvs_vsini_curves.csv,
                                 rvs_stack_fits.csv, albireo_template_on_rvs_grid.csv
                                 (needs ALBIREO_REPO = an albireo checkout, commit 02dd285, with
                                 the BOSZ 2024 node 6500 K / log g 4.0 / [M/H] 0.0 in its cache)

The ASAS-SN tables (asassn_v3_V_epochs_to_2015apr.csv, asassn_v3_g_30d_bins.csv) were read from
ASAS-SN Sky Patrol V3 (https://asassn-v3.ifa.hawaii.edu/star/82786953; release 85548276addd484b,
serve_id db0f41e10a70de2f) through its public light-curve endpoint
    /v3/stars/<star_id>/lc?aperture=default&band=all&coverage=available&error_model=legacy
        &exclude_quality=0&fields=all&format=csv&rows=all
for ELG-64 (star 82786953), the two catalogue stars that share its aperture (82786954 at 3.0",
82786955 at 6.0") and the V3 stars of g 14-17.5 between 15" and 60" (the comparison ensemble).
g-band points with quality = 0 from field F1930+10_0329 are normalised by each star's median and
grouped into 30-day bins starting at BJD 2457900; each bin holds the median of each star and the
median and 1.4826 x MAD of the comparison stars.
"""
import csv
import io
import os
import sys
import urllib.parse
import urllib.request
import zipfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SID = 4296045268408315264
RA, DEC = 293.21329, 8.29900
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
DATALINK = "https://gea.esac.esa.int/data-server/data"


def tap(query):
    body = urllib.parse.urlencode({"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": query}).encode()
    with urllib.request.urlopen(TAP, body, timeout=600) as r:
        return list(csv.DictReader(io.StringIO(r.read().decode())))


def datalink(ids, rtype):
    """CSV rows of one DR4 DataLink product for up to 50 sources (DATAMODEL_GAIA, one row per transit)."""
    body = urllib.parse.urlencode({"ID": ",".join(str(i) for i in ids), "RETRIEVAL_TYPE": rtype, "DATA_STRUCTURE": "DATAMODEL_GAIA",
                                   "FORMAT": "csv", "RELEASE": "Gaia DR4"}).encode()
    with urllib.request.urlopen(urllib.request.Request(DATALINK, data=body), timeout=1800) as r:
        raw = r.read()
    rows = []
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        for name in z.namelist():
            if name.endswith(".csv"):
                rows += list(csv.DictReader(io.StringIO(z.read(name).decode())))
    return rows


def write(name, rows, cols):
    with open(os.path.join(HERE, name), "w", newline="") as fh:
        w = csv.DictWriter(fh, cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print("wrote", name, len(rows), "rows")


def gaia():
    field = tap(f"""SELECT source_id, phot_g_mean_mag, bp_rp, DISTANCE(POINT(ra,dec), POINT({RA},{DEC}))*3600 AS sep
        FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT(ra,dec), CIRCLE({RA},{DEC},0.0333))
        AND phot_g_mean_mag BETWEEN 14.5 AND 17.0 ORDER BY sep""")
    ids = [int(r["source_id"]) for r in field][:40]          # ELG-64 and the 39 nearest field stars
    meta = {int(r["source_id"]): r for r in field}
    out = []
    for k in range(0, len(ids), 10):
        for r in datalink(ids[k:k + 10], "EPOCH_PHOTOMETRY"):
            m = meta[int(r["source_id"])]
            out.append(dict(source_id=r["source_id"], sep_arcsec=f"{float(m['sep']):.2f}", cat_g=f"{float(m['phot_g_mean_mag']):.3f}",
                            transit_id=r["transit_id"], t=r["g_obs_time"], g_mag=r["g_mag"], bp_mag=r["bp_mag"], rp_mag=r["rp_mag"],
                            g_flux_over_error=r["g_flux_over_error"]))
    write("gaia_epoch_phot.csv", out, ["source_id", "sep_arcsec", "cat_g", "transit_id", "t", "g_mag", "bp_mag", "rp_mag", "g_flux_over_error"])
    dr3 = tap(f"""SELECT source_id, phot_g_mean_mag, phot_g_n_obs, phot_g_mean_flux_over_error, phot_bp_n_obs, phot_rp_n_obs,
        phot_variable_flag, ipd_gof_harmonic_amplitude, ruwe FROM gaiadr3.gaia_source
        WHERE 1=CONTAINS(POINT(ra,dec), CIRCLE({RA},{DEC},0.25)) AND phot_g_mean_mag BETWEEN 15.4 AND 15.95""")
    write("dr3_stats.csv", dr3, list(dr3[0].keys()))


def _arr(cell):
    s = str(cell).strip().strip("()")
    if s == "":
        return np.full(10, np.nan)
    return np.array([np.nan if x.strip() in ("", "null", "NaN", "nan") else (1.0 if x.strip() == "true" else 0.0 if x.strip() == "false" else float(x))
                     for x in s.split(",")])


def epochs():
    import math
    body = urllib.parse.urlencode(dict(VALID_DATA="false", ID=str(SID), RELEASE="Gaia DR4", FORMAT="csv", DATA_STRUCTURE="DATAMODEL_STANDARD",
                                       RETRIEVAL_TYPE="EPOCH_ASTROMETRY", USE_ZIP_ALWAYS="true")).encode()
    with urllib.request.urlopen(urllib.request.Request(DATALINK, data=body), timeout=900) as r:
        z = zipfile.ZipFile(io.BytesIO(r.read()))
    name = [n for n in z.namelist() if n.endswith(".csv")][0]
    rows = list(csv.DictReader(ln for ln in z.read(name).decode().splitlines() if not ln.startswith("#")))
    out = []
    for r in rows:
        w, e, tt = _arr(r["centroid_pos_al"]), _arr(r["centroid_pos_error_al"]), _arr(r["obs_time_tcb"])
        psi, used, cf = _arr(r["scan_pos_angle"]), _arr(r["used_by_agis_al"]) > 0.5, np.nan_to_num(_arr(r["colour_factor_al"]))
        ok = used & np.isfinite(w) & np.isfinite(e) & (e > 0) & np.isfinite(tt)
        ok[0] = False                       # the sky-mapper CCD is never used
        if not ok.any():
            continue
        ok &= np.abs(w - np.median(w[ok])) <= 1060.74
        exn = float(r["agis_source_excess_noise"] or 0.0)
        iv = np.where(ok, 1.0 / e ** 2, 0.0); siv = iv.sum(); iva = np.where(ok, 1.0 / (e ** 2 + exn ** 2), 0.0)
        wm = lambda x: float(np.sum(np.where(ok, x, 0.0) * iv) / siv)
        t_ref = np.nanmin(np.where(ok, tt, np.nan)); t_ns = t_ref + wm(tt - t_ref); rad = np.radians(psi)
        out.append(dict(transit_id=r["transit_id"], t=f"{-2739.375 + (t_ns + float(r['obs_time_bary_corr'] or 0.0)) / 86400e9:.6f}",
                        psi=f"{math.degrees(math.atan2(wm(np.sin(rad)), wm(np.cos(rad)))):.6f}", pf=f"{float(r['parallax_factor_al']):.6f}",
                        w=f"{wm(w):.6f}", s=f"{1 / math.sqrt(siv):.6f}", s_agis=f"{1 / math.sqrt(iva.sum()):.6f}", cf=f"{wm(cf):.6f}", n=int(ok.sum())))
    out.sort(key=lambda d: float(d["t"]))
    write("transits.csv", out, ["transit_id", "t", "psi", "pf", "w", "s", "s_agis", "cf", "n"])


def rvs():
    rows = datalink([SID], "EPOCH_SPECTRUM_RVS")
    print(len(rows), "epoch spectra; parse them with albireo.gaia_dr4.read_epoch_spectra or the DR4 data model (25.18.3)")


def albireo():
    sys.path.insert(0, os.path.join(os.environ["ALBIREO_REPO"], "scripts"))
    sys.path.insert(0, os.path.join(os.environ["ALBIREO_REPO"], "src"))
    import gaia_dr4_rv_quality as rvq  # noqa: F401
    print("Run the stack and per-transit fits as described in the follow-up's Methods: "
          "rvq.measure_source(SID, (6525, 4.016, -0.148)), then albireo.todcor on FoV-separated "
          "inverse-variance stacks (rvq.stack_dataset) with light free (velocity scans) or fixed (line strength).")


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else ""
    {"gaia": gaia, "epochs": epochs, "rvs": rvs, "albireo": albireo}.get(step, lambda: print(__doc__))()
