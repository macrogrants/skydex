"""Nominal orbit: EMB-centric and geocentric two-body energy through a window (for criterion checks)."""
import os, sys, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mmsim2 import *
name, jd_a, jd_b = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
c = load_covel(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'covel.txt'))[name]; ep = c['epoch']
o = {q['des']: q for q in load_orbits(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'orbits.txt'))}[name]
sim, rx = base_sim(ep)
add_obj(sim, kep2cart(*c['el'], ep), o['A1'] / GMS, o['A2'])
direction = 1 if jd_a > ep else -1
sim.integrate(jd_a - ep if direction > 0 else jd_b - ep, exact_finish_time=1)
rows = []
for t in np.arange(jd_a, jd_b, 0.25) if direction > 0 else np.arange(jd_b, jd_a, -0.25):
    sim.integrate(t - ep, exact_finish_time=1)
    P = sim.particles; e, m, a = P[IE], P[IM], P[NB]
    emb = (np.array(e.xyz) * GM['earth'] + np.array(m.xyz) * GM['moon']) / GM_EM
    vemb = (np.array(e.vxyz) * GM['earth'] + np.array(m.vxyz) * GM['moon']) / GM_EM
    d = np.array(a.xyz) - emb; v = np.array(a.vxyz) - vemb
    dg = np.array(a.xyz) - np.array(e.xyz); vg = np.array(a.vxyz) - np.array(e.vxyz)
    rows.append((t, np.linalg.norm(d), 0.5 * v @ v - GM_EM / np.linalg.norm(d), np.linalg.norm(dg), 0.5 * vg @ vg - GM['earth'] / np.linalg.norm(dg)))
rows = np.array(sorted(rows))
pickle.dump(rows, open(f'out/edet_{name.replace(" ","_")}_{int(jd_a)}.pkl', 'wb'))
from agg import d as dd
for lab, ci, ri in [('EMB', 2, 1), ('geocentric', 4, 3)]:
    cap = (rows[:, ci] < 0) & (rows[:, ri] < 3 * R_HILL)
    if cap.any():
        print(f'{lab}: bound within 3RH {dd(rows[cap,0].min())} -> {dd(rows[cap,0].max())}  ({cap.sum()*0.25:.1f} d), min E {rows[:,ci].min():.3e}, r at minE {rows[rows[:,ci].argmin(), ri]:.4f}')
    else:
        print(f'{lab}: never bound within 3RH; min E {rows[:,ci].min():.3e}')
print('closest', dd(rows[rows[:,1].argmin(),0]), rows[:,1].min(), 'AU')
