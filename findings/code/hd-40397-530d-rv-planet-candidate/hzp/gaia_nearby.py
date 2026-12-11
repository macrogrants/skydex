"""Gaia DR3 sources with parallax > 31 mas and G < 15.5 (sync TAP caps at 2000 rows, so query in slices)."""
from astroquery.gaia import Gaia
from astropy.table import vstack
from pathlib import Path
Gaia.ROW_LIMIT = -1
from .data import RAW
OUT = RAW / "gaia_dr3_31mas.ecsv"
edges = [-5, 6, 8, 9, 10, 11, 12, 13, 14, 15.5]
parts = []
for lo, hi in zip(edges[:-1], edges[1:]):
    q = f"""SELECT source_id, ra, dec, pmra, pmdec, parallax, parallax_error, phot_g_mean_mag, bp_rp, radial_velocity,
    teff_gspphot, ruwe FROM gaiadr3.gaia_source WHERE parallax > 31 AND phot_g_mean_mag >= {lo} AND phot_g_mean_mag < {hi}"""
    r = Gaia.launch_job(q).get_results()
    assert len(r) < 2000, (lo, hi, len(r))
    print(lo, hi, len(r), flush=True)
    parts.append(r)
t = vstack(parts)
t.write(OUT, overwrite=True)
print(len(t), OUT)
