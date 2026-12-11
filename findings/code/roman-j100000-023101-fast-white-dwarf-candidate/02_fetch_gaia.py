"""Gaia DR3 sources (with proper motions) in a box. usage: 02_fetch_gaia.py name ra0 ra1 dec0 dec1"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmlib import *
name, ra0, ra1, d0, d1 = sys.argv[1], *map(float, sys.argv[2:6])
q = ("SELECT source_id, ra, dec, ra_error, dec_error, ref_epoch, parallax, parallax_error, pmra, pmra_error, pmdec, pmdec_error, "
     "phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, ruwe, astrometric_params_solved, classprob_dsc_combmod_quasar, "
     "classprob_dsc_combmod_galaxy FROM gaiadr3.gaia_source WHERE ra BETWEEN %f AND %f AND dec BETWEEN %f AND %f" % (ra0, ra1, d0, d1))
d = tap_sync(GAIA, q, ctx="gaia_" + name)
d.to_csv(W + "/ext/gaia_%s.csv" % name, index=False)
print(name, len(d), "with pm:", d.pmra.notna().sum())
