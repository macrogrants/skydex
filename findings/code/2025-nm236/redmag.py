"""Reduced magnitude m - 5 log10(r Delta) per MPC detection of 2025 NM236, with phase angle."""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nbfit
from tnolib import core
f = json.load(open(sys.argv[1])); obs = sorted(json.load(open(sys.argv[2]))[0]['ADES_DF'], key=lambda o: o['obstime'])
rows = [dict(t=o['obstime'], ra=float(o['ra']), dec=float(o['dec']), sra=1, sdec=1, stn=o['stn'], src='') for o in obs]
O = nbfit.Obs(rows); x = np.array(f['state'])
ra, dec, d = nbfit.predict(x, f['jd0'], O.jd_tdb, O.R)
P = nbfit.positions(x[None], f['jd0'], O.jd_tdb - d[0] / core.C_AUD)[0]
sun, _ = core.sun_bary(O.jd_tdb)
r = np.linalg.norm(P - sun, axis=1); D = d[0]; es = np.linalg.norm(O.R - sun, axis=1)
ph = np.degrees(np.arccos((r**2 + D**2 - es**2) / (2 * r * D)))
out = []
for o, ri, Di, p in zip(obs, r, D, ph):
    m = float(o['mag']); red = m - 5 * np.log10(ri * Di)
    out.append(dict(t=o['obstime'], stn=o['stn'], band=o['band'], mag=m, r=round(float(ri), 3), delta=round(float(Di), 3), phase=round(float(p), 2), reduced=round(float(red), 2)))
    print(o['obstime'][:16], o['stn'], o['band'], m, f"r={ri:.3f} D={Di:.3f} ph={p:.2f} red={red:.2f}")
json.dump(out, open(sys.argv[3], 'w'), indent=1)
