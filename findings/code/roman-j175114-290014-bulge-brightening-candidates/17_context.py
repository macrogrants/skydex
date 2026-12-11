"""Context of each final candidate: Roman magnitudes per filter (AB, catalogue reference), colours, Galactic
coordinates, crowding, and whether optical ground surveys could have seen it:
  ground_monitored   proxy: number of OGLE OCVS variables within 5 arcmin (OGLE-IV coverage) and of 2026 OGLE / KMTNet
                     events within 10 arcmin (the alert streams are active there)
  optical            from the F062 reference magnitude: <= 22 'optically accessible', fainter 'optically faint',
                     no F062 detection (the catalogues reach about AB 25) 'too extincted for optical surveys'
Usage: 17_context.py final.csv out.csv [tiles_dir_name]"""
import os, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from astropy.coordinates import SkyCoord
import astropy.units as u
C = pd.read_csv(sys.argv[1]); TD = os.path.join(WORK, sys.argv[3] if len(sys.argv) > 3 else "tiles")
V = pd.read_csv(os.path.join(WORK, "known_variables.csv"), low_memory=False); V = V[V.src == "OGLE-OCVS"]
E = pd.read_csv(os.path.join(WORK, "known_events.csv"))
rows = []
for c in C.itertuples():
    z = np.load(os.path.join(WORK, str(getattr(c, "tiles_dir", os.path.basename(TD))), f"{c.tile}.npz")); i = int(c.idx)
    r = dict(id=c.id, ra=c.ra, dec=c.dec)
    g = SkyCoord(c.ra * u.deg, c.dec * u.deg).galactic; r["l"] = float(g.l.wrap_at(180 * u.deg).deg); r["b"] = float(g.b.deg)
    for f in ("F062", "F087", "F146", "F184", "F213"):
        r["ref_" + f] = float(z["ref_" + f][i]) if "ref_" + f in z.files else np.nan
    r["F184-F213"] = r["ref_F184"] - r["ref_F213"]; r["F062-F213"] = r["ref_F062"] - r["ref_F213"]
    r["nn_d_arcsec"] = float(z["nn_d"][i]); r["crowd05"] = float(z["crowd05"][i])
    d = np.hypot((V.ra.values - c.ra) * np.cos(np.radians(c.dec)), V.dec.values - c.dec) * 60
    r["n_ogle_ocvs_5arcmin"] = int((d < 5).sum())
    d = np.hypot((E.ra.values - c.ra) * np.cos(np.radians(c.dec)), E.dec.values - c.dec) * 60
    r["n_ogle2026_10arcmin"] = int(((d < 10) & (E.survey.values == "OGLE")).sum()); r["n_kmt2026_10arcmin"] = int(((d < 10) & (E.survey.values != "OGLE")).sum())
    r["ground_monitored"] = "yes" if r["n_ogle_ocvs_5arcmin"] >= 5 or (r["n_ogle2026_10arcmin"] + r["n_kmt2026_10arcmin"]) >= 1 else ("sparse" if r["n_ogle_ocvs_5arcmin"] >= 1 else "no evidence")
    f62 = r["ref_F062"]; cov62 = any(k in z.files and z[k][i] > 0 for k in ("c_F062_E3", "c_F062_E5"))
    # F062 catalogues reach about AB 25 here; OGLE-IV reaches I ~ 21, i.e. roughly F062 <~ 22 for reddened bulge stars
    r["optical"] = ("optically accessible (F062 %.1f)" % f62 if f62 <= 22 else "optically faint (F062 %.1f)" % f62) if np.isfinite(f62) else ("not detected in F062 (>~25 AB): too extincted for optical surveys" if cov62 else "no F062 coverage")
    rows.append(r)
T = pd.DataFrame(rows); T.to_csv(sys.argv[2], index=False)
pd.set_option("display.width", 250); print(T.round(3).to_string(index=False))
