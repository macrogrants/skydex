from audit import *
from astropy.coordinates import SkyCoord
from astropy import units as u

for rv in [0, 100]:
    c = SkyCoord(
        float(a["ra"]) * u.deg,
        float(a["dec"]) * u.deg,
        distance=1 / plx * u.kpc,
        pm_ra_cosdec=float(a["pmra"]) * u.mas / u.yr,
        pm_dec=float(a["pmdec"]) * u.mas / u.yr,
        radial_velocity=rv * u.km / u.s,
    )
    X, Y, Z = c.galactic.cartesian.xyz.value
    U, V, W = c.galactic.velocity.d_xyz.value + [11.1, 245, 7.25]
    R = np.hypot(8.2 - X, Y)
    print("RV,XYZ,UVW,vphi", rv, [X, Y, Z], [U, V, W], ((8.2 - X) * V + Y * U) / R)
for k in "AB":
    r = next(csv.DictReader(open(root / ("ps" + k + ".csv"))))
    print("PS1", k, r["objID"], [r[f + "MeanPSFMag"] for f in "grizy"])

print("Selected hosts",len(read("sample")))
for star in read('gaiadr4.ap_xp'):
    print(star['source_id'], 'Fe/H, lower, upper, AG', vals(star,'feh_gspphot feh_gspphot_lower feh_gspphot_upper ag_gspphot'))
