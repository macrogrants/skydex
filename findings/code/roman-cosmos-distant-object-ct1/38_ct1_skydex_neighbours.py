"""Could the candidate be an object already on Skydex or in the ZTF alert stream at an earlier date? Propagate the bound-orbit
family of 34_ct1_orbit.py (Dchi2 <= 9) to the epoch of each nearby entry and report the smallest separation any family orbit reaches.
Observer: MPC site W84 (Cerro Tololo). For the two JWST entries the observer was at L2, which shifts a body at 30-45 au by at
most about 1 arcmin; that is added to the stated tolerance, not modelled.
usage: 38_ct1_skydex_neighbours.py <id> <tag>   -> work/transients/followup/<id>_skydex_neighbours.txt"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import orbfit as of
from astropy.time import Time
cid = sys.argv[1]; tags = sys.argv[2:] or ["-"]; out = "work/transients/followup"
N = [("decam-cosmos-kbo1 (Skydex)", 56335.24435, 149.99920, 2.04576),
     ("jwst-cosmos-web-47-moving-object (Skydex)", 59950.06397793982, 149.97365126687865, 2.393012594665136),
     ("jwst-cosmos-web-75-moving-object (Skydex)", 60315.84129717014, 150.48072771, 2.255456269),
     ("ZTF19aacxqmk (ALeRCE, 1 detection)", 58493.47278939979, 150.221319, 2.3731301)]
tt = Time([n[1] for n in N], format="mjd", scale="utc"); R, V = of.site_bary("W84", tt); L = []
for tag in tags:
    tag = "" if tag in ('""', "-") else tag; Fm = np.load("%s/%s%s_orbit_family.npz" % (out, cid, tag)); p = Fm["p"][Fm["dchi2"] <= 9.0]
    p = np.vstack([p[::max(1, len(p) // 1500)], Fm["p_best"][None]]); t0 = float(Fm["t0"])
    eph = of.Ephem(tt.tdb.mjd.min() - 3, max(tt.tdb.mjd.max(), t0) + 3); r, v = of.state_from_attr(p, Fm["Rref"], Fm["Vref"])
    ra, dec, rho, ma, md, _ = of.observe(eph, r, v, t0, tt.tdb.mjd, R, V); ra, dec = np.degrees(ra), np.degrees(dec)
    L.append("orbit family %s%s: %d bound orbits with Dchi2 <= 9, propagated from MJD %.2f" % (cid, tag, len(p), t0))
    for i, (name, mjd, a, d) in enumerate(N):
        sep = np.degrees(np.arccos(np.clip(np.sin(np.radians(d)) * np.sin(np.radians(dec[i])) + np.cos(np.radians(d)) * np.cos(np.radians(dec[i])) * np.cos(np.radians(ra[i] - a)), -1, 1)))
        L.append("   %-44s MJD %.2f (%s): family RA %.2f..%.2f Dec %.2f..%.2f; best-fit orbit %.2f deg away; closest family orbit %.2f deg away; family distance %.1f..%.1f au"
                 % (name, mjd, tt[i].iso[:10], ra[i].min(), ra[i].max(), dec[i].min(), dec[i].max(), sep[-1], sep.min(), rho[i].min(), rho[i].max()))
open("%s/%s_skydex_neighbours.txt" % (out, cid), "w").write("\n".join(L) + "\n"); print("\n".join(L))
