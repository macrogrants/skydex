import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, rebound
from tnolib import core
SH = __import__("os").environ.get("DECAM_ADES_DIR", "./decam_ades")  # DECam 2019 positions withheld pending MPC SARC approval

def mpc_rows(desig):
    js = json.load(open(f"./work/mpc/{desig.replace(' ','_')}_obs.json"))[0]["ADES_DF"]
    out = []
    for r in js:
        sra = float(r["rmsra"]) if r.get("rmsra") not in (None, "") else 0.2
        sde = float(r["rmsdec"]) if r.get("rmsdec") not in (None, "") else 0.2
        out.append(dict(t=r["obstime"], ra=float(r["ra"]), dec=float(r["dec"]),
                        sra=max(sra, 0.05), sdec=max(sde, 0.05), stn=r["stn"], src="MPC", band=r.get("band"), mag=r.get("mag")))
    return out

def decam_rows(packed, syst=0.05):
    out = []
    for l in open(f"{SH}/{packed}_ades.psv"):
        if l.startswith(("#", "!", "permID")) or "|" not in l: continue
        p = l.rstrip("\n").split("|")
        # permID|provID|trkSub|mode|stn|obsTime|ra|dec|rmsRA|rmsDec|astCat|mag|rmsMag|band|...
        s = np.hypot(float(p[8]), syst)
        out.append(dict(t=p[5], ra=float(p[6]), dec=float(p[7]), sra=s, sdec=np.hypot(float(p[9]), syst), stn=p[4], src="DECam(ours)", band=p[13], mag=p[11]))
    return out

def mpc_state(desig, jd_tdb0):
    """Barycentric ICRF state at jd_tdb0 from the MPC heliocentric ecliptic KEP elements (2-body to jd0)."""
    orb = json.load(open(f"./work/mpc/{desig.replace(' ','_')}_orb.json"))[0]["mpc_orb"][0]
    a, e, i, node, peri, M = orb["KEP"]["coefficient_values"]
    ep = orb["epoch_data"]["epoch"] + 2400000.5
    sim = rebound.Simulation(); sim.G = 1.0
    sim.add(m=core.GM_SUN)
    sim.add(primary=sim.particles[0], m=0, a=a, e=e, inc=np.radians(i), Omega=np.radians(node), omega=np.radians(peri), M=np.radians(M))
    p = sim.particles[1]
    eps = np.radians(84381.448 / 3600)
    Rx = np.array([[1, 0, 0], [0, np.cos(eps), -np.sin(eps)], [0, np.sin(eps), np.cos(eps)]])
    r = Rx @ np.array([p.x, p.y, p.z]); v = Rx @ np.array([p.vx, p.vy, p.vz])
    sp, sv = core.sun_bary(ep)
    rb = r + sp[0]; vb = v + sv[0]
    r1, v1 = core.kepler_prop(rb[None], vb[None], np.array([jd_tdb0 - ep]))
    return np.concatenate([np.asarray(r1).reshape(3), np.asarray(v1).reshape(3)])
