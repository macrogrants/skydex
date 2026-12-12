"""Imaging visits of the release -> pointing table and cone list for the white-dwarf catalogue query.
Input: release-wide visit index (first/last exposure of each visit, WFI01 reference pointing and roll).
-> work/wd/visits.csv (one row per distinct pointing of a visit), work/wd/cones.csv (cone centres, radius 0.75 deg, covering every pointing)"""
import sys; sys.path.insert(0, "code/wd")
from wdlib import *
import pandas as pd
d = pd.read_csv("work/transients/followup/CT1_third_roman_visits.csv"); d = d[(d.exposure_type == "WFI_IMAGE") & d.filt.isin(FILTS)].copy()
geom = geometry(); allc = np.vstack(list(geom.values())); uc, vc = allc[:, 0].mean(), allc[:, 1].mean(); rmax = np.hypot(allc[:, 0] - uc, allc[:, 1] - vc).max()
print("visits rows", len(d), "visits", d.visit.nunique(), "field half-diagonal %.0f arcsec" % rmax)
th = np.radians(d.roll_ref.values); xi = uc * np.cos(th) + vc * np.sin(th); eta = -uc * np.sin(th) + vc * np.cos(th)
ra_c = np.zeros(len(d)); dec_c = np.zeros(len(d))
for i, (x, e, a, b) in enumerate(zip(xi, eta, d.ra_ref.values, d.dec_ref.values)): ra_c[i], dec_c[i] = tan_deproject(x, e, a, b)
d["ra_cen"] = ra_c; d["dec_cen"] = dec_c
# within-visit pointing change between first and last exposure
g = d.groupby("visit"); sp = g.apply(lambda t: sep_arcsec(t.ra_ref.values[0], t.dec_ref.values[0], t.ra_ref.values[-1], t.dec_ref.values[-1]))
print("first-to-last pointing change within a visit (arcsec): median %.2f, 99%% %.2f, max %.1f; visits moving > 5 arcsec: %d" % (sp.median(), sp.quantile(0.99), sp.max(), (sp > 5).sum()))
d[["prog", "visit", "exp", "filt", "mjd_mid", "exptime", "ra_ref", "dec_ref", "roll_ref", "ra_cen", "dec_cen"]].to_csv(W + "/visits.csv", index=False)
# greedy cones of 0.75 deg radius around field centres: a centre joins a cone if within 0.2 deg (field half-diagonal ~0.58 deg incl. margin => covered)
pts = d[["ra_cen", "dec_cen", "prog"]].values; cones = []
for a, b, p in pts:
    for c in cones:
        if sep_arcsec(a, b, c[0], c[1]) < 0.2 * 3600 - 60: c[2].add(int(p)); break
    else: cones.append([a, b, {int(p)}])
pd.DataFrame([(i, c[0], c[1], 0.2 + rmax / 3600 + 0.01, " ".join(map(str, sorted(c[2])))) for i, c in enumerate(cones)], columns=["cone", "ra", "dec", "radius_deg", "progs"]).to_csv(W + "/cones.csv", index=False)
print("cones", len(cones), "radius %.3f deg" % (0.2 + rmax / 3600 + 0.01))
