"""How often does a random position in this field have galaxies as close and as bright as the two on the NE radio peak?
Legacy Surveys DR10 tractor sources within 6' of the host (Astro Data Lab). Galaxy A: 2.57" from the peak, r = 22.73;
galaxy B: 5.32", r = 21.10. Control: 200,000 random positions inside the central 5' radius."""
import json, numpy as np, pyvo
from astropy.coordinates import SkyCoord
import astropy.units as u
from common import *
rng = np.random.default_rng(7)
tap = pyvo.dal.TAPService("https://datalab.noirlab.edu/tap")
t = tap.search(f"SELECT ls_id, ra, dec, type, mag_r, mag_z FROM ls_dr10.tractor WHERE 't'=Q3C_RADIAL_QUERY(ra, dec, {HOST_RA}, {HOST_DEC}, 0.1)").to_table()
t.write("tables/ls_dr10_tractor_6arcmin.csv", overwrite=True)
mr = np.array(np.ma.filled(t["mag_r"], 99.0), float); mr[~np.isfinite(mr)] = 99
ra = np.array(t["ra"], float); de = np.array(t["dec"], float)
cd = np.cos(np.deg2rad(HOST_DEC)); x = (ra - HOST_RA)*cd*3600; y = (de - HOST_DEC)*3600
area = np.pi*(360.0)**2
out = {"n_sources_6arcmin": len(t)}
N = 200000; rr = 300*np.sqrt(rng.uniform(0, 1, N)); th = rng.uniform(0, 2*np.pi, N); px = rr*np.cos(th); py = rr*np.sin(th)
def frac(maglim, rad):
    m = mr <= maglim; n = int(m.sum()); dens = n/area
    from scipy.spatial import cKDTree
    d, _ = cKDTree(np.c_[x[m], y[m]]).query(np.c_[px, py])
    return dict(mag_r_limit=maglim, radius_arcsec=rad, n_sources=n, density_per_arcsec2=round(dens, 6), expected_count=round(dens*np.pi*rad**2, 4), frac_random_with_neighbour=round(float((d <= rad).mean()), 4)), d <= rad
a, ma = frac(22.74, 2.57); b, mb = frac(21.11, 5.32); c, mc = frac(22.74, 5.32)
out["A_like (r<=22.74 within 2.57 arcsec)"] = a; out["B_like (r<=21.11 within 5.32 arcsec)"] = b; out["any r<=22.74 within 5.32 arcsec"] = c
out["both_A_like_and_B_like_frac"] = round(float((ma & mb).mean()), 5)
json.dump(out, open("tables/chance_alignment.json", "w"), indent=1); print(json.dumps(out, indent=1))
