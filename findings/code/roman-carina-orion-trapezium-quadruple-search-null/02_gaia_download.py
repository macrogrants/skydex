"""Step 1b / Track 2 step 1: download every Gaia DR3 source (all astrometric solution types) inside the
release-image footprint padded by 2000 px (220 arcsec), from the ESA Gaia archive TAP service.

Inputs : work/trapezium/avm_wcs.json
Outputs: work/trapezium/queries/gaia_tiles/*.csv (raw responses, logged)
         work/trapezium/gaia_all.parquet (same rows, typed)
Run    : nice -n 19 ionice -c3 .venv/bin/python code/trapezium/02_gaia_download.py
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tlib import *
import qlog
import pandas as pd

a = json.load(open(os.path.join(W, "avm_wcs.json")))
poly = ", ".join("%.6f, %.6f" % (r, d) for r, d in a["padded_polygon_radec"])
where = "1 = CONTAINS(POINT('ICRS', ra, dec), POLYGON('ICRS', %s))" % poly
cols = """source_id, ref_epoch, ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error,
pmra, pmra_error, pmdec, pmdec_error, ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr,
dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr,
astrometric_params_solved, astrometric_n_good_obs_al, astrometric_gof_al, astrometric_excess_noise, astrometric_excess_noise_sig,
visibility_periods_used, ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak, ipd_frac_odd_win, duplicated_source,
nu_eff_used_in_astrometry, pseudocolour, phot_g_mean_mag, phot_g_mean_flux_over_error, phot_bp_mean_mag, phot_bp_mean_flux_over_error,
phot_rp_mean_mag, phot_rp_mean_flux_over_error, bp_rp, phot_bp_rp_excess_factor, radial_velocity, radial_velocity_error,
non_single_star, phot_variable_flag, l, b, ecl_lat, teff_gspphot, ag_gspphot, distance_gspphot"""
cols = " ".join(cols.split())
# The ESA archive stops anonymous jobs after 60 s. On 2026-12-11 a single POLYGON query over the whole footprint was ABORTED,
# a synchronous COUNT(*) returned HTTP 408, and even 0.25 x 0.125 deg POLYGON tiles were cancelled at 56 s, whereas CIRCLE,
# BOX and plain ra/dec range queries returned in seconds.  So the padded footprint is tiled with half-open ra/dec ranges
# (no overlap, no gaps); rows are then cut to the padded footprint locally and de-duplicated on source_id.
P = np.array(a["padded_polygon_radec"])
ra_edges = np.arange(np.floor(P[:, 0].min() * 2) / 2, P[:, 0].max() + 0.5, 0.5)
dec_edges = np.arange(np.floor(P[:, 1].min() * 4) / 4, P[:, 1].max() + 0.25, 0.25)
wcs = ImageWCS.from_json(a["array_wcs"])
PAD = a["pad_px"]
def inside(ra, dec, pad=PAD):
    x, y = wcs.world2pix(ra, dec)
    return (x >= -pad) & (x <= NX + pad) & (y >= -pad) & (y <= NY + pad)
frames = []; MAXREC = 400000
for i in range(len(ra_edges) - 1):
    for j in range(len(dec_edges) - 1):
        r1, r2, d1, d2 = ra_edges[i], ra_edges[i + 1], dec_edges[j], dec_edges[j + 1]
        gr, gd = np.meshgrid(np.linspace(r1, r2, 40), np.linspace(d1, d2, 40))
        if not inside(gr, gd, PAD + 600).any():
            continue
        q = ("SELECT %s FROM gaiadr3.gaia_source WHERE ra >= %.4f AND ra < %.4f AND dec >= %.4f AND dec < %.4f" % (cols, r1, r2, d1, d2))
        tag = "gaia_tile_ra%.2f_dec%.3f" % (r1, d1)
        p = qlog.tap_async(qlog.GAIA_TAP, q, os.path.join("gaia_tiles", tag), maxrec=MAXREC)
        t = pd.read_csv(p)
        assert len(t) < MAXREC, "tile hit MAXREC: " + tag
        print(tag, len(t), flush=True)
        frames.append(t)
d = pd.concat(frames, ignore_index=True)
n0 = len(d)
d = d.drop_duplicates("source_id")
d = d[inside(d.ra.values, d.dec.values)].reset_index(drop=True)
print(n0, "rows from tiles;", len(d), "unique rows inside the padded footprint;", d.astrometric_params_solved.value_counts().to_dict())
d.to_parquet(os.path.join(W, "gaia_all.parquet"))
qlog.note("gaia_all", "merged %d Gaia tiles -> %d unique sources inside padded footprint" % (len(frames), len(d)), file="work/trapezium/gaia_all.parquet")
