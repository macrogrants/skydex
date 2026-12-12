"""P95: ExoFOP TOI/CTOI match of the sector-95 pixel-vetted hits, by TIC and within 21 arcsec (TOI RA/Dec are sexagesimal).
Control: pi Men (TIC 261136679) -> TOI 144.01 by TIC and by position. Usage: xmatch_p95.py <vetted.csv> <toi.csv> <ctoi.csv> <out.json>"""
import sys, json, pandas as pd
from astropy.coordinates import SkyCoord; import astropy.units as u
v = pd.read_csv(sys.argv[1]); toi = pd.read_csv(sys.argv[2]); ctoi = pd.read_csv(sys.argv[3])
tc = SkyCoord(toi.RA.astype(str), toi.Dec.astype(str), unit=(u.hourangle, u.deg)); cc = SkyCoord(ctoi.RA.values * u.deg, ctoi.Dec.values * u.deg)
s = SkyCoord(84.291188 * u.deg, -80.469119 * u.deg)
out = {"control_pi_Men": {"by_tic": list(toi.TOI[toi["TIC ID"] == 261136679]), "within_21as": list(toi.TOI[tc.separation(s).arcsec < 21])}, "toi_rows": len(toi), "ctoi_rows": len(ctoi), "stars": {}}
for _, r in v.iterrows():
    s = SkyCoord(r.ra * u.deg, r.dec * u.deg)
    a = toi[(toi["TIC ID"] == r.tic) | (tc.separation(s).arcsec < 21)]; b = ctoi[(ctoi["TIC ID"] == r.tic) | (cc.separation(s).arcsec < 21)]
    out["stars"][str(int(r.tic))] = dict(verdict=r.verdict, P=r.P, toi=[f"{x.TOI} ({x['TFOPWG Disposition']}, P {x['Period (days)']})" for _, x in a.iterrows()], ctoi=[str(x) for x in b.CTOI])
json.dump(out, open(sys.argv[4], "w"), indent=1, default=str); print(json.dumps(out["control_pi_Men"]), sum(1 for x in out["stars"].values() if x["toi"] or x["ctoi"]), "of", len(out["stars"]), "matched")
