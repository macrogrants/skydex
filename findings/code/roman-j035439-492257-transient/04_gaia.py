"""Fetch Gaia DR3 sources for a field from the ESA Gaia archive TAP (public, anonymous) -> work/transients/<field>/gaia.csv
(the CDS TAPVizieR endpoint timed out from this machine on 2026-12-11, so ESA is used.)
usage: 04_gaia.py <field> <ra_min> <ra_max> <dec_min> <dec_max>"""
import sys, io, requests, pandas as pd
field, r0, r1, d0, d1 = sys.argv[1], *map(float, sys.argv[2:6])
q = ("SELECT source_id AS Source, ra AS RA_ICRS, dec AS DE_ICRS, phot_g_mean_mag AS Gmag, phot_bp_mean_mag AS BPmag, phot_rp_mean_mag AS RPmag, "
     "pmra AS pmRA, pmdec AS pmDE, parallax AS Plx, parallax_error AS e_Plx, phot_variable_flag AS VarFlag, ruwe AS RUWE "
     "FROM gaiadr3.gaia_source WHERE ra BETWEEN %f AND %f AND dec BETWEEN %f AND %f" % (r0, r1, d0, d1))
r = requests.post("https://gea.esac.esa.int/tap-server/tap/sync", data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q),
                  timeout=(20, 300), headers={"User-Agent": "python-requests"})
r.raise_for_status()
d = pd.read_csv(io.StringIO(r.text)); d.columns = ["Source", "RA_ICRS", "DE_ICRS", "Gmag", "BPmag", "RPmag", "pmRA", "pmDE", "Plx", "e_Plx", "VarFlag", "RUWE"]; d.to_csv("work/transients/%s/gaia.csv" % field, index=False)
print(field, len(d), "Gaia DR3 sources; G<18:", (d.Gmag < 18).sum(), "; VarFlag=VARIABLE:", (d.VarFlag == "VARIABLE").sum())
